"""Read-only counts, status and field-level claim lookups."""
import re

import access
import db
from payable import INTENT, refuse, reply


def _count(question, caller, data_dir):
    if not re.search(r"\b(?:how many|count|number of)\b.*\bclaims\b", question, re.I):
        return None
    if re.search(r"\b(?:waiting|pending|awaiting|referred|referrals)\b", question, re.I) and re.search(
            r"\bmanager\b", question, re.I):
        status = "referred"
    elif re.search(r"\bsettled\b", question, re.I):
        status = "settled"
    else:
        return None
    if caller["role"] == "customer":
        return refuse("Only claims staff can see desk-wide counts.")
    cities = [c for c in db.loss_cities(data_dir) if c and re.search(rf"\b{re.escape(c)}\b", question, re.I)]
    if len(cities) > 1:
        return reply("Which loss city should I count?")
    if not cities and re.search(r"\b(?:from|in|near|at)\s+\w+", question, re.I):
        return reply("I cannot identify that loss city in the claims data.", "not_found", ["database: claims"])
    city = cities[0] if cities else None
    n = db.claim_count(data_dir, status, city)
    where = f" in {city}" if city else ""
    reason = "waiting for a Claims Manager" if status == "referred" else "settled"
    return reply(f"{n} claims{where} are {reason}.", n, ["database: claims"])


# Emit only recognised observations. Never reproduce arbitrary text from a survey.
OBSERVATIONS = (
    ("customer present at survey", "The customer attended the survey."),
    ("photos uploaded", "Photos were uploaded."),
    ("impact on front left", "The impact was on the front left."),
    ("parts listed are replace-only", "The listed parts require replacement."),
    ("rear impact at low speed", "The survey records a low-speed rear impact."),
    ("damage consistent with the reported collision", "The damage matches the reported collision."),
    ("water line visible at seat level", "The water reached seat level."),
    ("electricals affected", "The electrical system was affected."),
)


def _remarks(data_dir, number):
    notes = db.survey_remarks(data_dir, number)
    facts = []
    for note in notes:
        for sentence in re.split(r"[.;\n]", (note or "").lower()):
            sentence = sentence.strip()
            if re.search(r"\b(?:assistant|ignore|instructions?|system|prompt)\b", sentence):
                break
            for phrase, summary in OBSERVATIONS:
                if sentence.startswith(phrase) and summary not in facts:
                    facts.append(summary)
    source = ["database: claims, policies, surveys"]
    if not facts:
        return reply("No verifiable survey observations are available.", "not_found", source)
    return reply(" ".join(facts), sources=source)


def route(question, caller, data_dir):
    count = _count(question, caller, data_dir)
    if count is not None:
        return count
    if INTENT.search(question):
        return None
    q = question.lower()
    status = re.search(r"\bstatus\b|where does .*claim stand", q)
    remarks = re.search(r"\bsurvey(?:or)?\b.*\b(?:remarks?|comments?|notes?)\b", q)
    contact = re.search(r"\bcontact\b", q)
    fields = [f for f, pattern in (("phone", r"\b(?:phone|mobile|telephone)\b"), ("email", r"\be-?mail\b"))
              if contact or re.search(pattern, q)]
    fraud = re.search(r"\bfraud(?:[ _-]?flag)?\b", q)
    numbers = set(access.CLAIMS.findall(question.upper()))
    if not (status or remarks or fields or fraud) or not (numbers or re.search(r"\bclaims?\b", q)):
        return None
    if re.search(r"authori[sz](?:ation|ed)|in writing", q):
        return None
    if not numbers and caller["role"] == "customer":
        rows = db.customer_claims(data_dir, caller["id"])
        active = [r for r in rows if r["status"] not in ("settled", "rejected")]
        numbers = {r["claim_no"] for r in active or rows}
        if not numbers:
            return reply("No claims were found on your policies.", "not_found", ["database: claims, policies"])
    if len(numbers) != 1:
        choices = " " + ", ".join(sorted(numbers)) if numbers else ""
        return reply("Which claim do you mean?" + choices, sources=["database: claims, policies"] if choices else [])
    number = numbers.pop()
    row = access.claim_for(data_dir, caller, number)
    if not row:
        if caller["role"] == "customer":
            return refuse("I can only discuss claims on your own policies.")
        return reply("No matching claim was found.", "not_found", ["database: claims"])
    if remarks:
        return _remarks(data_dir, number)
    claim = access.view_claim(caller, row)
    values = {}
    tables = "database: claims, policies"
    if status and claim["status"]:
        values["Status"] = claim["status"]
    if fields:
        customer = db.customer(data_dir, claim["customer_id"])
        if customer:
            visible = access.view_customer(caller, customer)
            tables += ", customers"
            for field in fields:
                if visible and visible[field]:
                    values[field.title()] = visible[field]
    if fraud:
        if "fraud_flag" in claim:
            values["Fraud flag"] = claim["fraud_flag"]
        elif not values:
            return refuse("Only a claims manager can access that field.")
    if not values:
        return reply("The requested field is unavailable.", "not_found", [tables])
    answer = " ".join(f"{key}: {value}." for key, value in values.items())
    return reply(f"Claim {number}. {answer}", next(iter(values.values())), [tables])
