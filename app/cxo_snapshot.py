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

if __name__ == "__main__":
    snap = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(snap, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for m in snap["metrics"]:
        print(f"{m['name']}: {m['value']} {m['unit']}  [{m['basis']}]")
    print("wrote", OUT)
