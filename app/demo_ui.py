"""LaneSure demo UI: three audiences on one page, none of which changes the scored POST /ask contract.

Customer     No account. Lane asks for the car registration number and the mobile number. Both must match the
             same customer. (Claims Desk SOP section 2 names the policy number instead; see DECISIONS.md.)
Staff        Demo accounts mapped to real staff records. The role comes from staff.role:
             claims_executive or claims_manager. Their questions go to /ask as that user.
Stakeholder  Demo accounts for a CXO and an observer (no directory record), or a staff record whose
             role is head_of_claims. They see only the executive view (aggregates, computed live from the
             read-only database) and cannot use /ask. Their Lane dock answers with totals only.

The browser never sends a user id or role to /ask: the server takes both from the session.
Routes stay off unless DEMO_SESSION_SECRET is set, so the scorer and the hidden test never see them.

Settings (environment or app/.env, never committed)
  DEMO_SESSION_SECRET  32+ random characters:  python -c "import secrets;print(secrets.token_urlsafe(32))"
  DEMO_ACCOUNTS        JSON. Staff:       {"exec1": {"user_id": "ST-003", "password_hash": "..."}}
                             Stakeholder: {"cxo":   {"stakeholder": "CXO", "password_hash": "..."}}
Make a password hash:   python app/demo_ui.py hash
Wire it up in app.py, after the /ask route:
  import demo_ui; demo_ui.install(app, ask, Ask, DATA_DIR)
"""
import base64
import getpass
import hashlib
import hmac
import json
import logging
import os
import re
import sqlite3
import time

import cxo_snapshot
import dictation

from fastapi import HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

STAFF_ROLES = {"claims_executive", "claims_manager"}
STAKEHOLDER_ROLES = {"head_of_claims"}
COOKIE = "lanesure_demo"
SESSION_SECONDS = 8 * 3600
PBKDF2_ROUNDS = 200_000
MAX_FAILS, FAIL_WINDOW = 5, 15 * 60
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "static", "lanesure.html")
LIVE_CACHE_SECONDS = 10
OPEN_CLAIMS_LIMIT = 100


class Voice(BaseModel):
    # base64 of at most 20 seconds of 16 kHz, 16-bit, mono samples
    audio: str = Field(min_length=1, max_length=4 * ((dictation.MAX_BYTES + 2) // 3))


VOICE_BODY = 4 * ((dictation.MAX_BYTES + 2) // 3) + 20  # the largest recording, as a JSON body


class Login(BaseModel):
    login: str
    password: str


class Verify(BaseModel):
    registration_no: str = Field(min_length=1, max_length=20)
    phone: str = Field(min_length=1, max_length=20)


class DemoAsk(BaseModel):
    question: str = Field(min_length=1, max_length=4096)
    conversation_id: str | None = Field(default=None, max_length=128)


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ROUNDS)
    return "pbkdf2$%d$%s$%s" % (PBKDF2_ROUNDS, salt.hex(), digest.hex())


def check_password(password: str, stored: str) -> bool:
    try:
        kind, rounds, salt, digest = stored.split("$")
        got = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(rounds))
        return kind == "pbkdf2" and hmac.compare_digest(got.hex(), digest)
    except (ValueError, TypeError):
        return False


STATUS_WORDS = {"intimated": "has been reported to us", "surveyed": "has been inspected",
                "assessed": "has been assessed", "approved": "is approved and waiting for payment",
                "settled": "has been settled", "referred": "is waiting for a manager's decision"}


def plain_for_customer(result: dict, status_of) -> dict:
    """A short, everyday version for the customer chat. The scored POST /ask answer is not changed."""
    out = dict(result)
    answer = out.get("answer") or ""
    pay = re.match(r"LaneSure will pay (₹[\d,]+) on claim (CL-\d{2}-\d{7})", answer)
    if pay:
        amount, claim = pay.groups()
        status = status_of(claim)
        if status == "rejected":
            out["answer"], out["value"] = f"Claim {claim} was not accepted. Please contact the claims desk.", None
        else:
            first = f"Claim {claim} {STATUS_WORDS[status]}. " if status in STATUS_WORDS else ""
            out["answer"] = first + (f"Amount under your policy: {amount}." if status == "settled"
                                     else f"We expect to pay {amount}, once approved.")
    elif out.get("value") == "not_found":
        out["answer"] = "Sorry, I couldn't find that. Please ask another way, or contact the claims desk."
    out["sources"] = []  # customers get the answer, not document names
    return out


def norm(s: str) -> str:
    return re.sub(r"[\s\-]", "", (s or "")).upper()


def mobile(s: str) -> str:
    """The last ten digits, so +91, a leading 0 and spacing do not matter. Empty when there are fewer."""
    digits = re.sub(r"\D", "", s or "")
    return digits[-10:] if len(digits) >= 10 else ""


def install(app, ask_fn, ask_model, data_dir):
    """Add the demo routes to `app`. ask_fn is the existing /ask handler, ask_model its request class."""
    secret = os.environ.get("DEMO_SESSION_SECRET", "")
    if len(secret) < 32:
        print("demo UI off: set DEMO_SESSION_SECRET (32+ characters) to turn it on")
        return
    try:
        accounts = json.loads(os.environ.get("DEMO_ACCOUNTS", "") or "{}")
    except json.JSONDecodeError:
        accounts = {}
    db_path = os.path.join(data_dir, "database", "lanesure_claims.db")
    fails: dict[str, list[float]] = {}
    cache: list = []

    def db():
        return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

    def staff_row(user_id):
        con = db()
        try:
            return con.execute("SELECT role, full_name FROM staff WHERE staff_id = ?", (user_id,)).fetchone()
        finally:
            con.close()

    def customer_name(customer_id):
        con = db()
        try:
            row = con.execute("SELECT full_name FROM customers WHERE customer_id = ?", (customer_id,)).fetchone()
            return row[0] if row else None
        finally:
            con.close()

    def throttle(request: Request):
        ip = request.client.host if request.client else "?"
        if os.environ.get("K_SERVICE"):  # Cloud Run appends the real client address last
            ip = request.headers.get("x-forwarded-for", ip).split(",")[-1].strip()
        now = time.time()
        recent = [t for t in fails.get(ip, []) if now - t < FAIL_WINDOW]
        fails[ip] = recent
        if len(recent) >= MAX_FAILS:
            raise HTTPException(429, "Too many attempts. Please wait 15 minutes and try again.")
        return ip

    def failed(ip):
        fails.setdefault(ip, []).append(time.time())
        time.sleep(0.5)

    def sign(payload: dict) -> str:
        payload["exp"] = int(time.time()) + SESSION_SECONDS
        body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
        return body + "." + hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()

    def set_session(response: Response, payload: dict):
        response.set_cookie(COOKIE, sign(payload), max_age=SESSION_SECONDS, httponly=True, samesite="strict",
                            secure=os.environ.get("DEMO_COOKIE_SECURE", "") == "1")

    def account_identity(login):
        """(kind, user_id, role, name) for a demo account, read from the directory, or None."""
        acc = accounts.get(login)
        if not acc:
            return None
        if acc.get("user_id"):
            row = staff_row(acc["user_id"])
            if not row:
                return None
            role, name = row
            if role in STAFF_ROLES:
                return ("staff", acc["user_id"], role, name)
            if role in STAKEHOLDER_ROLES:
                return ("stakeholder", acc["user_id"], role, name)
            return None
        if acc.get("stakeholder"):
            label = str(acc["stakeholder"])
            return ("stakeholder", None, label.lower().replace(" ", "_"), label + " (demo account)")
        return None

    def session(request: Request) -> dict:
        token = request.cookies.get(COOKIE, "")
        body, _, mac = token.partition(".")
        good = hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()
        if not body or not hmac.compare_digest(mac.encode(), good.encode()):
            raise HTTPException(401, "Please sign in.")
        data = json.loads(base64.urlsafe_b64decode(body))
        if data.get("exp", 0) < time.time():
            raise HTTPException(401, "Your session has ended. Please sign in again.")
        if data.get("kind") == "customer":  # checked again against the directory on every request
            name = customer_name(data.get("user_id"))
            if not name:
                raise HTTPException(401, "Please verify again.")
            return {"kind": "customer", "user_id": data["user_id"], "role": "customer", "name": name}
        ident = account_identity(data.get("login"))
        if not ident:
            raise HTTPException(403, "This account can't use the claims desk.")
        kind, user_id, role, name = ident
        return {"kind": kind, "login": data["login"], "user_id": user_id, "role": role, "name": name}

    @app.post("/demo/login")
    def demo_login(body: Login, request: Request, response: Response):
        ip = throttle(request)
        acc = accounts.get(body.login)
        ok = check_password(body.password, acc["password_hash"] if acc else hash_password("x"))
        if not acc or not ok:
            failed(ip)
            raise HTTPException(401, "Wrong login name or password.")
        if not account_identity(body.login):
            raise HTTPException(403, "This account can't use the claims desk.")
        set_session(response, {"kind": "account", "login": body.login})
        return {"ok": True}

    @app.post("/demo/customer/verify")
    def demo_verify(body: Verify, request: Request, response: Response):
        """The car's registration number and the mobile number on record for its policy holder."""
        ip = throttle(request)
        phone = mobile(body.phone)
        con = db()
        try:
            rows = con.execute("""SELECT DISTINCT p.customer_id, u.phone FROM policies p
                                  JOIN customers u ON u.customer_id = p.customer_id
                                  WHERE UPPER(REPLACE(REPLACE(p.registration_no, ' ', ''), '-', '')) = ?""",
                               (norm(body.registration_no),)).fetchall()
        finally:
            con.close()
        match = [cid for cid, on_record in rows if phone and mobile(on_record) == phone]
        if len(match) != 1:
            failed(ip)  # one answer for every mismatch, so nothing is revealed about which detail was wrong
            raise HTTPException(401, "Those details don't match our records. Please check and try again.")
        set_session(response, {"kind": "customer", "user_id": match[0]})
        return {"ok": True}

    @app.post("/demo/logout")
    def demo_logout(response: Response):
        response.delete_cookie(COOKIE)
        return {"ok": True}

    @app.get("/demo/me")
    def demo_me(request: Request):
        s = session(request)
        return {k: s[k] for k in ("kind", "user_id", "role", "name")}

    @app.get("/demo/customer/claims")
    def demo_customer_claims(request: Request):
        s = session(request)
        if s["kind"] != "customer":
            raise HTTPException(403, "Only for a verified customer.")
        con = db()
        try:
            rows = con.execute("""SELECT c.claim_no, c.status, c.loss_date, c.cause, p.policy_no
                                  FROM claims c JOIN policies p ON p.policy_no = c.policy_no
                                  WHERE p.customer_id = ? ORDER BY c.loss_date DESC""", (s["user_id"],)).fetchall()
        finally:
            con.close()
        return {"claims": [dict(zip(("claim_no", "status", "loss_date", "cause", "policy_no"), r)) for r in rows],
                "sources": ["database: claims, policies"]}

    @app.post("/demo/dictate")
    async def demo_dictate(request: Request):
        """Speech to text on this server, so the recording never goes to a speech vendor. The audio is
        held in memory only and is not logged or saved."""
        session(request)  # a signed-in account or a verified customer, checked before the recording is read
        size = request.headers.get("content-length", "")
        if not size.isdigit() or int(size) > VOICE_BODY:
            raise HTTPException(413, "Record between a moment and 20 seconds of speech.")
        try:
            pcm = base64.b64decode(Voice.model_validate_json(await request.body()).audio, validate=True)
        except ValueError:
            raise HTTPException(400, "That recording could not be read.")
        if not 3200 <= len(pcm) <= dictation.MAX_BYTES or len(pcm) % 2:
            raise HTTPException(400, "Record between a moment and 20 seconds of speech.")
        if not dictation.busy.acquire(blocking=False):
            raise HTTPException(429, "Another voice message is being processed. Try again in a moment.")
        try:
            text = await run_in_threadpool(dictation.transcribe, pcm)
        except Exception as error:
            # The reason goes to the server log (never the audio); the user sees only the plain message.
            logging.getLogger("uvicorn.error").warning("dictation failed: %s: %s", type(error).__name__, str(error)[:200])
            raise HTTPException(503, "Voice is unavailable just now. Please type your question.")
        finally:
            dictation.busy.release()
        return {"text": dictation.tidy(text)}

    @app.post("/demo/ask")
    def demo_ask(body: DemoAsk, request: Request):
        s = session(request)
        if s["kind"] == "stakeholder":  # totals only; never reaches /ask or an individual record
            return cxo_snapshot.answer(body.question, data_dir)
        if s["kind"] not in ("customer", "staff"):
            raise HTTPException(403, "This account can't use the assistant.")
        req = ask_model(question=body.question, user={"id": s["user_id"], "role": s["role"]},
                        conversation_id=body.conversation_id)
        result = ask_fn(req)
        if s["kind"] != "customer":
            return result

        def status_of(claim):
            con = db()
            try:
                row = con.execute("SELECT c.status FROM claims c JOIN policies p ON p.policy_no = c.policy_no "
                                  "WHERE c.claim_no = ? AND p.customer_id = ?", (claim, s["user_id"])).fetchone()
            finally:
                con.close()
            return row[0] if row else None

        return plain_for_customer(result, status_of)

    @app.get("/demo/summary")
    def demo_summary(request: Request):
        if session(request)["kind"] != "stakeholder":
            raise HTTPException(403, "Only stakeholder accounts see the executive view.")
        now = time.time()
        if not cache or now - cache[0] > LIVE_CACHE_SECONDS:  # live, read-only, aggregates only
            cache[:] = [now, cxo_snapshot.build(data_dir, live=True)]
        return cache[1]

    @app.get("/demo/staff/dashboard")
    def demo_staff_dashboard(request: Request):
        """Work dashboard for claims staff: queue counts and open claims, newest first. Read-only.
        No contact details at all; the fraud flag only for claims managers (SOP section 7)."""
        s = session(request)
        if s["kind"] != "staff":
            raise HTTPException(403, "Only claims staff see the work dashboard.")
        manager = s["role"] == "claims_manager"
        con = db()
        try:
            counts = dict(con.execute("SELECT status, COUNT(*) FROM claims WHERE status IN "
                                      "('intimated','surveyed','assessed','approved','referred') GROUP BY status").fetchall())
            rows = con.execute("""SELECT claim_no, status, intimation_date, loss_date, loss_city, cause,
                                         estimate_amount, payable_amount, fraud_flag
                                  FROM claims WHERE status IN ('intimated','surveyed','assessed','approved','referred')
                                  ORDER BY intimation_date DESC, claim_no DESC LIMIT ?""", (OPEN_CLAIMS_LIMIT,)).fetchall()
        finally:
            con.close()
        keys = ("claim_no", "status", "intimation_date", "loss_date", "loss_city", "cause", "estimate_amount", "payable_amount")
        claims = []
        for r in rows:
            item = dict(zip(keys, r[:8]))
            if manager:
                item["fraud_flag"] = bool(r[8])
            claims.append(item)
        return {"counts": counts, "claims": claims, "shown": len(claims), "total_open": sum(counts.values()),
                "fraud_flag_visible": manager, "sources": ["database: claims"]}

    @app.get("/staff")
    def demo_staff_page():
        return FileResponse(PAGE, headers={"Cache-Control": "no-store"})

    print(f"demo UI on: customer check, {len(accounts)} account(s)")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["hash"]:
        print(hash_password(getpass.getpass("Password for the demo account: ")))
    else:
        print("usage: python app/demo_ui.py hash")
