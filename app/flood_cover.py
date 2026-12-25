"""Is flood damage covered? Answered from the wording of the policy concerned. No amounts, no claim decisions."""
import re
import sqlite3
from datetime import date
from pathlib import Path

import access
import db
import retrieval

FLOOD = re.compile(r"\b(?:flood(?:s|ed|ing)?|inundat\w*|water[ -]?logg\w*|submerged|washed away|baa?dh|baarh)\b")
COVER = re.compile(r"\b(?:cover(?:s|ed|age)?|insur(?:ance|ed)|claim|pay|paid|money|milega|milegi|mil sakta)\b")
# Another subject in the same question: leave it to the other handlers rather than answer half of it.
OTHER = re.compile(
    r"\b(?:how much|how many|kitn\w*|amount|payable|deduct\w*|depreci\w*|approv\w*|who|which claims?|status|"
    r"deadline|days|hours|report\w*|intimat\w*|late|tow\w*|rental|hire|garage|surveyor|circular|relief|"
    r"rc|consumables?|tyres?|batter\w*|bonus|ncb|premium|theft|stolen|fire|collision|accident|"
    r"house|home|health|life|bike|scooter|two[ -]?wheeler|laptop|phone|mobile|belongings|bag)\b")
ENGINE = re.compile(r"\b(?:engine|hydrostatic|crank\w*|start(?:ed|ing)?)\b")


def _cars(caller, policies, data_dir):
    """The policies to answer for: the one named, else the customer's own that are still running."""
    sql = "SELECT registration_no, start_date, end_date, wording_version, addons FROM policies WHERE "
    if policies:
        sql, params = sql + "policy_no = ?", (policies[0],)
        if caller["role"] == "customer":
            sql, params = sql + " AND customer_id = ?", params + (caller["id"],)
        return db._rows(data_dir, sql, params)
    if caller["role"] != "customer":
        return []
    rows = db._rows(data_dir, sql + "customer_id = ? ORDER BY start_date", (caller["id"],))
    return [r for r in rows if r["end_date"] >= retrieval.TODAY.isoformat()] or rows


def _clauses(root, start):
    """The governing wording's clauses, only if they still say what the answer relies on."""
    name, text = retrieval.wording(root, start)
    index = retrieval.clauses(text)
    if not ("flood" in index["C1"] and "water entering" in index["E4"] and "Engine Protect" in index["E4"]):
        raise ValueError("The flood clauses changed")
    limit = re.search(r"exceeds (\d+%) of the IDV", index["C7"])[1]
    period = re.search(r"within (\d+ (?:hours|days)) of the loss", index["F1"])[1]
    return name, limit, period


def route(question, caller, data_dir):
    q = question.lower()
    if not FLOOD.search(q) or not COVER.search(q) or OTHER.search(q) or access.CLAIMS.search(question.upper()):
        return None
    if re.search(r"\d", access.POLICIES.sub(" ", question.upper())):
        return None
    if caller.get("role") not in retrieval.STAFF | {"customer"}:
        return retrieval.denied()
    policies = sorted(set(access.POLICIES.findall(question.upper())))
    if len(policies) > 1:
        return None
    root = Path(data_dir) / "documents"
    try:
        cars = _cars(caller, policies, data_dir)
        if not cars and (policies or caller["role"] == "customer"):
            return retrieval.missing()
        found = [_clauses(root, date.fromisoformat(c["start_date"])) for c in cars] or [_clauses(root, retrieval.TODAY)]
        if any(not name.endswith(f"{car['wording_version']}.pdf") for car, (name, _, _) in zip(cars, found)):
            return retrieval.missing()
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, sqlite3.Error):
        return retrieval.missing()

    engine = bool(ENGINE.search(q))
    opening = ("Engine damage caused by water entering it while the car is driven or cranked in water is covered "
               "only with the Engine Protect add-on." if engine else
               "Yes, flood damage to the insured car is covered. Do not start or drive it if water has entered it: "
               "engine damage caused that way is covered only with the Engine Protect add-on.")
    lines = [opening]
    for car in cars:
        protect = "EP" in (car["addons"] or "").split(",")
        start, end = (date.fromisoformat(car[key]).strftime("%d %b %Y") for key in ("start_date", "end_date"))
        lines.append(f"{car['registration_no']}: Engine Protect is {'' if protect else 'not '}on this policy, "
                     f"which runs from {start} to {end}.")
    if cars:
        lines.append("Cover applies only if the policy was running on the day of the flood.")
    limit = found[0][1]
    lines.append(f"If the repair estimate is more than {limit} of the insured value (IDV), it is settled as a total "
                 "loss: the IDV less the deductibles.")
    periods = sorted({period for _, _, period in found})
    lines.append(f"Report the loss to us within {' or '.join(periods)} of the flood (check your policy)."
                 if len(periods) > 1 else f"Report the loss to us within {periods[0]} of the flood.")
    sources = [f"{name}, clauses C1, C7, E4 and F1" for name in dict.fromkeys(name for name, _, _ in found)]
    if cars:
        sources.append("database: policies")
    return retrieval.reply(None if engine else "yes", " ".join(lines), *sources)
