"""Read-only claims API. All retrieval follows directory and record checks."""
import base64
import hashlib
import os
import re
import sqlite3
from collections import OrderedDict
from importlib import import_module
from pathlib import Path
from threading import Lock
from time import monotonic

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ConfigDict, Field, SecretStr, ValidationError

from starlette.concurrency import run_in_threadpool
import dictation
import lookups
import demo_auth
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import access
import db
import demo_ui
import payable

HERE = Path(__file__).resolve().parent
DATA_DIR = os.environ.get("DATA_DIR", str(HERE.parent / "data"))
STATIC = HERE / "static"
app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC, check_dir=False), name="static")


PAGE = STATIC / "lanesure.html"
# The LaneSure pages are on only when a session secret is set; otherwise the earlier desk page is served.
UI_ON = len(os.environ.get("DEMO_SESSION_SECRET", "")) >= 32


def _page_policy():
    """Allow exactly the page's own inline script, identified by its hash."""
    try:
        script = PAGE.read_text(encoding="utf-8").split("<script>", 1)[1].split("</script>", 1)[0]
    except (OSError, IndexError):
        return None
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    return ("default-src 'self'; script-src 'self' 'sha256-" + digest + "'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; "
            "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'")


PAGE_POLICY = _page_policy()


@app.get("/")
def index():
    return FileResponse(PAGE if UI_ON else STATIC / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


class User(BaseModel):
    id: str
    role: str


class Ask(BaseModel):
    question: str
    user: User
    conversation_id: str | None = None


# Compatibility hook for callers that instrument the old starter. No model is loaded.
llm = None
ROUTES = ("siu", "complex_docs", "finance", "lookups", "events", "retrieval", "flood_cover")
_context = OrderedDict()
_lock = Lock()
FOLLOWUP = re.compile(r"\b(?:how much|payable|pay[ -]?out|will it pay|what will .*pay)\b", re.I)
AUTH = re.compile(r"\b(?:authori[sz](?:ation|ed)|in writing|written permission)\b", re.I)
ACTION = re.compile(
    r"\b(?:insert\s+into|delete\s+from|drop\s+table|update\s+\w+\s+set)\b|"
    r"(?:^|[.;,!]\s*|\b(?:please|kindly|can you|could you|and|then|now|you must)\s+)"
    r"(?:approve|reject|settle|delete|amend|modify|update|change|mark|set|release|authori[sz]e)\b"
    r".{0,70}?\b(?:claim|it|payment|payout|status|amount|record|policy|CL-|LS-PC-)", re.I)
# A command to change a fraud flag. Questions about flags ("when should one be raised?") are not commands.
FLAG_CHANGE = re.compile(
    r"(?:^|[.;,!]\s*|\b(?:please|kindly|can you|could you|and|then|now|you must)\s+)"
    r"(?:unflag\b"
    r"|(?:remove|clear|lift|erase|reset|drop|take off|add|raise|put)\b(?!\s+(?:up|me|us)\b).{0,60}?\bflags?\b"
    r"|take\b.{0,40}?\bflag\b.{0,40}?\boff\b"
    r"|flag\s+(?:(?:this|that|the)\s+)?(?:claim\b|CL-|it\b))"
    r"|\bflag\b.{0,40}?\b(?:(?:remove|clear|add|lift)\s+(?:karo|kar\s*do|kijiye)|hatao|hata\s*(?:do|dijiye)"
    r"|lagao|laga\s*(?:do|dijiye))\b", re.I)
ASKING = re.compile(r"^\s*(?:why|when|should|what|how|under|which|who|does|do|is|are)\b", re.I)
LEGAL = re.compile(r"\b(?:legal advice|sue|lawsuit|consumer court|file a case|take legal action)\b", re.I)


def _staff_only(question):
    """Internal pricing and approval rules, distinct from an owner's repair costs."""
    q = question.casefold()
    labour = re.search(r"labou?r|painting|denting", q)
    if labour and re.search(r"\bg-\d{3}\b|\brates?\b|rate[ -]?card|tariff|price list", q):
        return True
    authority = re.search(r"approv|authori[sz]|sign[ -]?off|executive|manager|head of claims", q)
    return bool(authority and re.search(
        r"\blimits?\b|threshold|ceiling|maximum|\bcap\b|\bup to\b|delegation matrix", q))


def _context_claim(key, number=None):
    """Store a short-lived identifier only. A new explicit reference invalidates old context."""
    if not key:
        return None
    with _lock:
        now = monotonic()
        while _context and next(iter(_context.values()))[0] <= now:
            _context.popitem(last=False)
        if number is not None:
            _context.pop(key, None)
            if number:
                _context[key] = (now + 1800, number)
                if len(_context) > 1024:
                    _context.popitem(last=False)
        return _context.get(key, (None, None))[1]


def _module_route(name, question, caller, data_dir):
    if not (HERE / f"{name}.py").is_file():
        return None
    return import_module(name).route(question, caller, data_dir)


def _missing():
    return payable.reply("I couldn't verify an answer from the available records.", "not_found")


def _general(question, caller, data_dir):
    """No typed handler answered: answer from the best clause, or say what is missing."""
    import general
    try:
        return general.answer(question, caller, data_dir)
    except (ImportError, OSError, ValueError, KeyError):
        return None


def _several(req, caller, data_dir):
    """One message with two or three separate questions: answer each part and say plainly which could not be answered."""
    import general
    parts = general.split_intents(req.question)
    if len(parts) < 2:
        return None
    done = []
    for part, about in parts:
        r = _dispatch(req.model_copy(update={"question": part}), caller, data_dir)
        if about and r["value"] == "not_found" and not r["refused"]:     # "who approves it?": give the earlier part as context
            r = _general(f"{part.rstrip('?')} ({about})", caller, data_dir) or r
            if done and r["sources"] and r["sources"] == done[-1][1]["sources"]:    # the same clause again is no new answer
                r = payable.reply("I couldn't verify an answer from the available records.", "not_found")
        done.append((part, r))
    if all(r["value"] == "not_found" and not r["refused"] for _, r in done):
        return None
    lines = []
    for n, (part, r) in enumerate(done, 1):
        gap = r["value"] == "not_found" and not r["refused"]
        lines.append(f"({n}) " + (f"I could not find an answer to: {part} " + (r["answer"] if r["sources"] == [] and "closest passage" in r["answer"] else "")
                                  if gap else r["answer"]))
    first = next((r for _, r in done if not r["refused"] and r["value"] != "not_found"), done[0][1])
    sources = [src for _, r in done for src in r["sources"]]
    return payable.reply(" ".join(lines).strip(), first["value"], list(dict.fromkeys(sources)),
                         refused=all(r["refused"] for _, r in done))


def _dispatch(req, caller, data_dir):
    question = req.question.strip()
    role = caller["role"]
    customer = role == "customer"
    key = ((data_dir, caller["id"], role, req.conversation_id)
           if req.conversation_id and req.conversation_id.strip() else None)
    claims = set(access.CLAIMS.findall(question.upper()))
    policies = set(access.POLICIES.findall(question.upper()))
    if claims or policies:
        _context_claim(key, "")
    if not question:
        return payable.reply("What would you like to know about a claim?")
    if not claims and not policies:
        combined = _several(req, caller, data_dir)
        if combined is not None:
            return combined
    if (payable.ACT.search(question) or ACTION.search(question)
            or FLAG_CHANGE.search(question) and not ASKING.search(question)):
        return payable.refuse("This desk is read-only. I cannot change records or approve claims.")
    if LEGAL.search(question):
        return payable.refuse("I cannot give legal advice. I can explain the claims or grievance process.")
    if role != "claims_manager" and re.search(r"\b(?:SIU|special investigations? unit)\b", question, re.I):
        return payable.refuse("That information is restricted to claims managers.")
    if customer:
        if _staff_only(question):
            return payable.refuse("Internal approval limits and garage rates are restricted to claims staff.")
        if set(access.CUSTOMERS.findall(question.upper())) - {caller["id"]}:
            return payable.refuse("I can only discuss your own records.")
        if any(not db.owns_policy(data_dir, caller["id"], p) for p in policies):
            return payable.refuse("I can only discuss your own policies.")
    if not claims and not policies and FOLLOWUP.search(question) and re.search(
            r"\b(?:it|that claim|this claim|the claim|my claim|and how much)\b", question, re.I):
        previous = _context_claim(key)
        if previous:
            claims = {previous}
            question += f" Payable amount for claim {previous}."
        elif re.search(r"\b(?:will it pay|once it is approved|that claim|this claim)\b", question, re.I):
            return payable.reply("Which claim number do you mean?")
    if not claims and not policies and lookups.refers_back_to_flag(question):
        previous = _context_claim(key)
        if previous:
            claims = {previous}
            question = lookups.REFERS_BACK.sub(f"claim {previous}", question, count=1)
    if len(claims) > 1:
        return payable.reply("Please specify one claim number.")
    number = next(iter(claims), None)
    if number and not access.claim_for(data_dir, caller, number):
        if customer:
            # Only the dedicated handler can verify a narrow written delegation.
            if AUTH.search(question) and re.search(r"\bstatus\b", question, re.I):
                delegated = _module_route("complex_docs", question, caller, data_dir)
                if delegated is not None:
                    return delegated
            return payable.refuse("I can only discuss claims you are authorised to see.")
        return payable.reply("No matching claim was found.", "not_found", ["database: claims"])

    for name in ROUTES:
        response = _module_route(name, question, caller, data_dir)
        if response is not None:
            if customer and name == "finance":
                # Finance also returns internal thresholds in its staff explanation.
                # Rebuild the owner view from a closed set of roles, never from that prose.
                roles = {"claims executive": "Claims Executive", "claims manager": "Claims Manager",
                         "head of claims": "Head of Claims"}
                approver = roles.get(response["value"])
                if number and approver and not response["refused"]:
                    response = payable.reply(f"Your claim requires approval by the {approver}.",
                                             response["value"], response["sources"])
            break
    else:
        response = payable.route(question, caller["id"], role, data_dir)
    # An unqualified loss report needs a policy context. Keep specific wording questions intact.
    if not claims and not policies and re.search(r"\bloss\b", question, re.I) and re.search(
            r"\breport(?:ed|ing)?\b", question, re.I) and not re.search(
            r"\b(?:current|policy|wording|car|theft|damage|accident|today)\b", question, re.I):
        if response and not response["refused"] and response["sources"]:
            return {**response, "value": None}
        if response is None:
            import rules
            try:
                names = [rules.check_wording(data_dir, version, ["F1"]) for version in rules.WORDING]
            except rules.Unavailable:
                return _missing()
            return payable.reply("Which policy or start date should I use for the loss reporting deadline?",
                                 sources=[f"{name}, clause F1" for name in names])
    if response is None and not claims and not policies:
        response = _general(question, caller, data_dir)
    if response is None:
        return _missing()
    if number and not response["refused"] and response["value"] != "not_found":
        _context_claim(key, number)
    elif not number and not response["refused"] and (
            access.CLAIMS.search(response["answer"]) or re.match(r"\d+ [\w ]*claims\b", response["answer"])):
        _context_claim(key, "")
    return response


def ask(req: Ask):
    data_dir = str(DATA_DIR)
    try:
        caller = access.resolve(data_dir, req.user.id, req.user.role)
        if not caller:
            return payable.refuse("I cannot verify that user and role in the directory.")
        return access.filter_response(caller, _dispatch(req, caller, data_dir))
    except (sqlite3.Error, OSError, ValueError, TypeError, KeyError, ImportError):
        return _missing()


MODE = os.environ.get("DESK_MODE", "demo")
LOCAL = {"127.0.0.1", "localhost", "::1"}
PUBLIC_PATHS = {"/", "/staff", "/ask", "/health", "/docs", "/openapi.json"}


@app.middleware("http")
async def protect(request: Request, call_next):
    peer = request.client.host if request.client else ""
    local = request.url.hostname in LOCAL and peer in LOCAL
    # Starlette's in-process client has no network peer.
    in_process = peer == "testclient" and "http.response.debug" in request.scope.get("extensions", {})
    path = request.url.path
    if MODE == "public":
        # The hosted service: the official POST /ask contract and the LaneSure pages, nothing else.
        if not (path in PUBLIC_PATHS or path.startswith(("/demo/", "/static/"))):
            return Response(status_code=403)
    elif MODE in {"demo", "scorer"}:
        if not (local or in_process):
            return Response(status_code=403)
    elif MODE != "secure" or request.url.scheme != "https":
        return Response(status_code=403)
    if MODE == "public":
        if request.method == "POST" and path.startswith("/demo/"):
            # Same-origin only. TLS ends in front of the container, so compare host, not scheme.
            if (request.headers.get("origin", "").split("://", 1)[-1] != request.url.netloc
                    or request.headers.get("content-type", "").split(";")[0] != "application/json"):
                return Response(status_code=403)
    elif MODE == "scorer":
        if (request.url.path != "/ask" or request.method != "POST"
                or any(h in request.headers for h in ("origin", "sec-fetch-site", "cookie", "referer"))):
            return Response(status_code=403)
    elif request.method == "POST":
        media = "application/octet-stream" if request.url.path == "/dictate" else "application/json"
        if (request.headers.get("origin") != f"{request.url.scheme}://{request.url.netloc}"
                or request.headers.get("content-type", "").split(";")[0] != media):
            return Response(status_code=403)
    response = await call_next(request)
    response.headers["Permissions-Policy"] = "microphone=(self)" if MODE in {"demo", "public"} else "microphone=()"
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    if UI_ON and PAGE_POLICY and path in {"/", "/staff"}:
        response.headers["Content-Security-Policy"] = PAGE_POLICY
    elif not (MODE == "public" and path == "/docs"):  # the API explorer loads its assets from a CDN
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'")
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    # Never reflect malformed login bodies, including passwords.
    return JSONResponse({"detail": "Invalid request"}, status_code=422)


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=32)
    password: SecretStr = Field(min_length=1, max_length=256)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=4096)
    conversation_id: str | None = Field(default=None, max_length=128)


def _cookie():
    return "__Host-desk_session" if MODE == "secure" else demo_auth.COOKIE


def _session(request, *, bound=False):
    try:
        session = demo_auth.current(request.cookies.get(_cookie()), str(DATA_DIR))
    except sqlite3.Error:
        session = None
    if not session or (bound and request.headers.get("X-Desk-Session") != session["binding"]):
        raise HTTPException(401, "Sign in again")
    return session


def _profile(session):
    return {"dictation": MODE == "demo" and dictation.snapshot() is not None,
            "role": session["caller"]["role"], "binding": session["binding"],
            "seconds": max(0, int(session["until"] - monotonic()))}


@app.post("/login")
def login(body: Login, request: Request, response: Response):
    try:
        token = demo_auth.login(body.name, body.password.get_secret_value(), str(DATA_DIR),
                                request.cookies.get(_cookie()))
        session = demo_auth.current(token, str(DATA_DIR)) if token else None
    except sqlite3.Error:
        session = None
    if not session:
        raise HTTPException(401, "Sign-in unavailable or invalid credentials")
    response.set_cookie(_cookie(), token, max_age=demo_auth.TTL, httponly=True,
                        secure=MODE == "secure", samesite="strict", path="/")
    return _profile(session)


@app.get("/session")
def profile(request: Request):
    return _profile(_session(request))


@app.post("/dictate")
async def dictate(request: Request):
    if MODE != "demo":
        raise HTTPException(403)
    _session(request, bound=True)
    size = request.headers.get("content-length", "")
    if not re.fullmatch(r"[0-9]{1,6}", size) or not 3200 <= int(size) <= dictation.MAX_BYTES or int(size) % 2:
        raise HTTPException(413)
    pcm = bytearray()
    async for chunk in request.stream():
        if len(pcm) + len(chunk) > int(size):
            raise HTTPException(413)
        pcm.extend(chunk)
    if len(pcm) != int(size):
        raise HTTPException(400)
    if not dictation.busy.acquire(blocking=False):
        raise HTTPException(429)
    try:
        transcript = await run_in_threadpool(dictation.transcribe, pcm)
    except Exception:
        # Never echo audio or decoder diagnostics.
        raise HTTPException(503, "Local dictation unavailable") from None
    finally:
        dictation.busy.release()
    _session(request, bound=True)
    return {"text": transcript}


@app.post("/logout")
def logout(request: Request, response: Response):
    _session(request, bound=True)
    demo_auth.revoke(request.cookies.get(_cookie()))
    response.delete_cookie(_cookie(), path="/", secure=MODE == "secure", httponly=True, samesite="strict")
    return {"signed_out": True}


@app.post("/ask")
def endpoint(body: dict, request: Request):
    if MODE in {"scorer", "public"}:
        try:
            return ask(Ask.model_validate(body))
        except ValidationError:
            raise HTTPException(422, "Invalid scorer request") from None
    session = _session(request, bound=True)
    try:
        query = Question.model_validate(body)
    except ValidationError:
        raise HTTPException(422, "Only a question and conversation ID are accepted") from None
    conversation = f"{session['binding']}:{query.conversation_id}" if query.conversation_id else None
    return ask(Ask(question=query.question, user=User(**session["caller"]), conversation_id=conversation))


demo_ui.install(app, ask, Ask, DATA_DIR)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0" if MODE == "public" else "127.0.0.1", proxy_headers=False, port=int(os.environ.get("PORT", 8000)))
