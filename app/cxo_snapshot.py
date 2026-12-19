"""Executive (CXO) metrics from the read-only claims database and the document folder.

Used two ways:
  live      demo_ui calls build(data_dir) on each stakeholder request (cached a few seconds), so the view
            follows the database as it changes.
  snapshot  python app/cxo_snapshot.py writes app/static/cxo_snapshot.json, a fixed copy for a fallback.
Every figure is aggregate: no names, contacts or claim-level personal details leave the database.
"""
import collections
import datetime as dt
import json
import os
import re
import sqlite3
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("DATA_DIR", os.path.join(HERE, "..", "data"))
OUT = os.path.join(HERE, "static", "cxo_snapshot.json")


def days(a, b):
    return (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days


def build(data_dir=None, live=False):
    data_dir = data_dir or DATA_DIR
    db_file = os.path.join(data_dir, "database", "lanesure_claims.db")
    con = sqlite3.connect(f"file:{db_file}?mode=ro", uri=True)
    q = lambda sql, *a: con.execute(sql, a).fetchall()
    first, last = q("SELECT MIN(intimation_date), MAX(intimation_date) FROM claims")[0]
    period = f"{first} to {last} (claims intimated)"
    metrics = []

    # 1. Claim volumes
    by_status = dict(q("SELECT status, COUNT(*) FROM claims GROUP BY status"))
    total = sum(by_status.values())
    metrics.append({
        "name": "Claim volumes", "value": f"{total:,}", "unit": "claims",
        "breakdown": [[k, v] for k, v in sorted(by_status.items(), key=lambda kv: -kv[1])],
        "definition": "Count of claims by current status. 'referred' is the queue waiting for a Claims Manager.",
        "range": period, "source": "database: claims", "basis": "measured"})

    # 2. Turnaround: intimation to first payment, settled claims
    rows = q("""SELECT c.intimation_date, MIN(p.paid_on) FROM claims c JOIN payments p ON p.claim_no = c.claim_no
                WHERE c.status = 'settled' GROUP BY c.claim_no""")
    tat = sorted(days(a, b) for a, b in rows if a and b)
    within7 = sum(1 for d in tat if d <= 7)
    metrics.append({
        "name": "Turnaround time", "value": f"{statistics.median(tat):g}", "unit": "days, median",
        "breakdown": [["90th percentile", f"{tat[int(0.9 * (len(tat) - 1))]} days"],
                      ["Paid within 7 days of intimation", f"{within7 / len(tat):.0%}"],
                      ["Settled claims measured", f"{len(tat):,}"]],
        "definition": "Days from intimation to the first payment, for settled claims. The SOP's 7-day target starts "
                      "at the last document, which the database does not record, so this is a proxy.",
        "range": period, "source": "database: claims, payments", "basis": "proxy"})

    # 3. Disputed / reopened
    g = dict(q("SELECT status, COUNT(*) FROM grievances WHERE claim_no IS NOT NULL GROUP BY status"))
    disputed = q("SELECT COUNT(DISTINCT claim_no) FROM grievances WHERE claim_no IS NOT NULL")[0][0]
    g_first, g_last = q("SELECT MIN(raised_on), MAX(raised_on) FROM grievances")[0]
    metrics.append({
        "name": "Disputed claims", "value": f"{disputed:,}", "unit": f"claims ({disputed / total:.1%} of all)",
        "breakdown": [["Grievance open", g.get("open", 0)], ["Grievance resolved", g.get("resolved", 0)],
                      ["Reopened claims", "not recorded"]],
        "definition": "Claims with at least one customer grievance. The database has no reopen history, "
                      "so reopened claims cannot be counted.",
        "range": f"{g_first} to {g_last} (grievances raised)", "source": "database: grievances, claims",
        "basis": "partial"})

    # 4. Payment exceptions
    settled_no_pay = q("""SELECT COUNT(*) FROM claims c WHERE c.status = 'settled'
                          AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.claim_no = c.claim_no)""")[0][0]
    pay_not_settled = q("""SELECT COUNT(DISTINCT p.claim_no) FROM payments p JOIN claims c ON c.claim_no = p.claim_no
                           WHERE c.status <> 'settled'""")[0][0]
    mismatch = q("""SELECT COUNT(*) FROM (SELECT c.claim_no FROM claims c JOIN payments p ON p.claim_no = c.claim_no
                    WHERE c.status = 'settled' AND c.payable_amount IS NOT NULL
                    GROUP BY c.claim_no HAVING SUM(p.amount) <> MAX(c.payable_amount))""")[0][0]
    multi = q("SELECT COUNT(*) FROM (SELECT claim_no FROM payments GROUP BY claim_no HAVING COUNT(*) > 1)")[0][0]
    exceptions = settled_no_pay + pay_not_settled + mismatch + multi
    metrics.append({
        "name": "Payment exceptions", "value": f"{exceptions:,}", "unit": "exception cases",
        "breakdown": [["Settled, no payment recorded", settled_no_pay], ["Payment on a claim not settled", pay_not_settled],
                      ["Paid total differs from payable", mismatch], ["More than one payment", multi]],
        "definition": "Checks between claim status, payable amount and payment records. A claim can appear in "
                      "more than one check. More than one payment can be legitimate (e.g. garage and policyholder).",
        "range": period, "source": "database: claims, payments", "basis": "measured"})

    # 5. Source coverage: document inventory
    docs = os.path.join(data_dir, "documents")
    kinds = collections.Counter()
    for root, _, files in os.walk(docs):
        for f in files:
            kinds[os.path.splitext(f)[1].lower() or "(none)"] += 1
    n_docs = sum(kinds.values())
    metrics.append({
        "name": "Source coverage", "value": f"{n_docs:,}", "unit": "files in the document set",
        "breakdown": [[k, v] for k, v in kinds.most_common()],
        "definition": "Files available to the assistant, by type. How many the pipeline actually reads and "
                      "cites is not reported by the API, so ingestion coverage is not shown here.",
        "range": "Document folder as of the snapshot", "source": "DATA_DIR/documents (file listing)",
        "basis": "partial"})

    # 6. Operating cost
    metrics.append({
        "name": "Operating cost", "value": "₹0", "unit": "model and hosting spend",
        "breakdown": [["Models", "free tiers only (Gemini, OpenRouter :free)"], ["Hosting", "free tier, if deployed"],
                      ["Staff time and support", "not included"]],
        "definition": "Assumed from the project rule to use free tiers only. No billing or usage data is available.",
        "range": "Hackathon build", "source": "Project rules (AGENTS.md rule 7)", "basis": "assumed"})

    con.close()
    mode = ("Live: computed from the read-only database when this page asked for it."
            if live else "Snapshot: built once by app/cxo_snapshot.py; it does not follow later changes.")
    return {"title": "Executive view", "live": live,
            "generated": dt.datetime.now().isoformat(timespec="seconds"),
            "database": "lanesure_claims.db (read-only)", "metrics": metrics,
            "limits": [mode,
                       "Aggregate figures only; no customer or claim-level personal data leaves the server.",
                       "Turnaround is a proxy: the database has no 'last document received' date.",
                       "Reopened claims, ingestion coverage and real operating cost are not in the data.",
                       "The metric definitions are this demo's own and have not been validated with the business.",
                       "The hackathon database is a fixed file, so live figures only change if that file changes."]}

OPEN_STATUSES = ("intimated", "surveyed", "assessed", "approved", "referred")
CAN_ANSWER = ("I can give totals on claim volumes and queues, amounts paid and pending, turnaround, disputes, "
              "payment exceptions, documents and operating cost.")
INDIVIDUAL = re.compile(
    r"\b(?:CL|CU|LS|ST|GR|GA)-?\d|\b[A-Z]{2}\d{2}[A-Z]{1,3}\d{4}\b|\bfraud|"
    r"\b(?:who|whom|whose|which (?:claim|customer|person|garage|surveyor|policy)\w*|names?|phone|mobile|e-?mails?|"
    r"address(?:es)?|contacts?|policy ?holders?|list|largest|biggest|highest|smallest|lowest|oldest)\b", re.I)
BREAKDOWN = (r"\b(?:today|yesterday|week|month|quarter|year|january|february|march|april|in may|june|july|august|"
             r"september|october|november|december|20\d\d|since|between|city|cities|garages?|cashless|"
             r"reimbursement|theft|fire|flood|collision|accident|engine)\w{0,2}\b")


STATUS_LABELS = {"referred": "waiting for a Claims Manager", "intimated": "intimated", "surveyed": "surveyed",
                 "assessed": "assessed", "approved": "approved", "settled": "settled", "rejected": "rejected"}


def words_of(text):
    return set(text.split())


# A question is answered only when every word left after these belongs to ONE kind of total. A person, a place,
# a condition or a second subject is otherwise answered with a figure that was never asked for.
FILLER = words_of("a an the of on in for to and or but is are was were be been do does did have has had we our us you "
                  "i me my it its this that these those there here what which how much many number count total totals "
                  "all so far till until now currently overall please show tell give can could would will any some "
                  "still yet by as at from with per each claim claims case cases amount amounts value money rupee "
                  "rupees kitna kitne")
MONEY = words_of("much amount amounts value money rupee rupees kitna")
COUNT = words_of("many number count kitne")
OPEN_WORDS = words_of("open pending queue backlog")
WAITING = words_of("waiting awaiting pending unpaid outstanding")
PAY = words_of("pay paid payment payments")
ESTIMATE = words_of("estimate estimates estimated exposure liability")
TOPICS = {  # metric: (words that name it, other words that may come with it)
    "Disputed claims": ("dispute disputes disputed grievance grievances complaint complaints",
                        "open resolved reopened raised"),
    "Payment exceptions": ("exception exceptions mismatch mismatches", "payment payments"),
    "Turnaround time": ("turnaround tat long fast days time",
                        "day settle settled settlement take takes median average intimation first payment paid "
                        "pay within 7 90 percentile"),
    "Source coverage": ("document documents file files sources coverage", "source set"),
    "Operating cost": ("operating hosting running", "cost costs model spend"),
}


def rupees(amount):
    """Indian digit grouping: 1234567 -> ₹12,34,567."""
    s = str(int(round(amount)))
    head, tail = s[:-3], s[-3:]
    if head:
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head)
        return f"₹{head},{tail}"
    return "₹" + tail


def answer(question, data_dir):
    """The executive dock. Totals only, computed here from the read-only database: no model, no /ask,
    and no individual claim or person ever named in a reply."""
    def reply(text, value=None, sources=(), refused=False):
        return {"answer": text, "value": value, "sources": list(sources), "refused": refused}

    def decline():
        return reply(CAN_ANSWER, "not_found")

    q = " ".join(question.lower().split())
    if INDIVIDUAL.search(question):
        return reply("I only give totals in the executive view. I can't discuss individual claims or people, "
                     "or fraud flags.", refused=True)

    data_dir = data_dir or DATA_DIR
    db_file = os.path.join(data_dir, "database", "lanesure_claims.db")
    con = sqlite3.connect(f"file:{db_file}?mode=ro", uri=True)
    try:
        cities = [c for (c,) in con.execute("SELECT DISTINCT loss_city FROM claims") if c]
        if re.search(BREAKDOWN, q) or any(c.lower() in q for c in cities):
            return reply("I don't break totals down by place, period, cause or payment mode. " + CAN_ANSWER,
                         "not_found")
        by_status = dict(con.execute("SELECT status, COUNT(*) FROM claims GROUP BY status").fetchall())
        paid = con.execute("SELECT COALESCE(SUM(amount), 0), COUNT(*), COUNT(DISTINCT claim_no) "
                           "FROM payments").fetchone()
        approved = con.execute("SELECT COUNT(*), COALESCE(SUM(payable_amount), 0) FROM claims WHERE status = ?",
                               ("approved",)).fetchone()
        estimate = con.execute("SELECT COALESCE(SUM(estimate_amount), 0) FROM claims WHERE status IN (?,?,?,?,?)",
                               OPEN_STATUSES).fetchone()[0]
    finally:
        con.close()
    total, open_total = sum(by_status.values()), sum(by_status.get(s, 0) for s in OPEN_STATUSES)

    if any(c.isalpha() and not c.isascii() for c in question):
        return decline()  # a word in another script would be skipped by the word check below
    words = set(re.findall(r"[a-z0-9]+", q))
    content = words - FILLER
    money, counting = bool(words & MONEY), bool(words & COUNT)

    def only(allowed):
        return bool(content) and content <= allowed

    def waiting_for_payment():
        lead = f"{approved[0]:,} claims are approved and waiting for payment"
        if counting and not money:
            return reply(lead + ".", approved[0], ["database: claims"])
        return reply(f"{lead}, {rupees(approved[1])} in total.", rupees(approved[1]) if money else None,
                     ["database: claims"])

    def open_estimate():
        return reply(f"Open claims are estimated at {rupees(estimate)} in total, across {open_total:,} claims.",
                     rupees(estimate), ["database: claims"])

    for name, (core, extra) in TOPICS.items():
        if content & words_of(core) and only(words_of(core) | words_of(extra)):
            m = {x["name"]: x for x in build(data_dir, live=True)["metrics"]}[name]
            parts = "; ".join(f"{k}: {v}" for k, v in m["breakdown"])
            lead = {"Disputed claims": "{value} {unit} have a grievance.",
                    "Payment exceptions": "{value} payment exception cases.",
                    "Turnaround time": "{value} {unit} from intimation to first payment (a proxy).",
                    "Source coverage": "{value} {unit}.",
                    "Operating cost": "{value} {unit}, assumed, with no billing data."}[name]
            return reply(f"{lead.format(value=m['value'], unit=m['unit'])} {parts}.", None, [m["source"]])

    not_paid = re.search(r"\bnot (?:yet |been )*paid\b", q)
    if "not" in content and not not_paid:
        return decline()
    if only(WAITING | PAY | {"approved", "not"}) and (not_paid or content & {"unpaid", "outstanding"}
                                                     or (content & WAITING and content & PAY)
                                                     or (money and content & WAITING)):
        return waiting_for_payment()
    if only(ESTIMATE | {"open"}) and content & ESTIMATE:
        return open_estimate()
    if only(OPEN_WORDS):
        if money:
            return open_estimate()
        parts = "; ".join(f"{s}: {by_status.get(s, 0):,}" for s in OPEN_STATUSES)
        return reply(f"{open_total:,} claims are open. {parts}.", open_total, ["database: claims"])
    if only({"pay", "paid", "payment", "payments", "payout", "payouts", "made", "recorded", "settled"}) and (
            content & {"pay", "paid", "payment", "payments", "payout", "payouts"}):
        if counting and not money:
            if content & {"payments", "payouts"}:
                return reply(f"{paid[1]:,} payments are recorded.", paid[1], ["database: payments"])
            return reply(f"{paid[2]:,} claims have a recorded payment.", paid[2], ["database: payments"])
        return reply(f"{rupees(paid[0])} has been paid, in {paid[1]:,} payments on {paid[2]:,} claims.",
                     rupees(paid[0]), ["database: payments"])
    if only({"waiting", "referred", "manager", "managers"}) and (
            "referred" in content or ("waiting" in content and content & {"manager", "managers"})):
        content = {"referred"}
    if only(set(STATUS_LABELS) | {"open"}) and content & set(STATUS_LABELS):
        if money:
            if content == {"approved"}:
                return waiting_for_payment()
            if content == {"settled"}:
                return reply(f"{rupees(paid[0])} has been paid, in {paid[1]:,} payments.", rupees(paid[0]),
                             ["database: payments"])
            return decline()
        named = [(by_status.get(s, 0), label) for s, label in STATUS_LABELS.items() if s in content]
        if "open" in content:
            named.insert(0, (open_total, "open"))
        parts = "; ".join(f"{n:,} {label}" for n, label in named)
        return reply(f"Of {total:,} claims: {parts}.", named[0][0] if len(named) == 1 else None, ["database: claims"])
    if only(words_of("summary overview headline headlines dashboard figures numbers doing key")):
        metrics = build(data_dir, live=True)["metrics"]
        parts = "; ".join(f"{m['name']}: {m['value']} {m['unit']}" for m in metrics)
        return reply(parts + ".", None, ["database: claims, payments, grievances"])
    listed = words_of("volume volumes status statuses breakdown filed registered lodged received")
    if not money and content <= listed and words & (words_of("claim claims") | listed):
        parts = "; ".join(f"{k}: {v:,}" for k, v in sorted(by_status.items(), key=lambda kv: -kv[1]))
        return reply(f"{total:,} claims in all. {parts}.", total, ["database: claims"])
    return decline()


if __name__ == "__main__":
    snap = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(snap, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for m in snap["metrics"]:
        print(f"{m['name']}: {m['value']} {m['unit']}  [{m['basis']}]")
    print("wrote", OUT)
