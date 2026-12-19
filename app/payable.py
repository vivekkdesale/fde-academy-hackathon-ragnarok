"""The "payable amount for a claim" route. No language model is involved."""
import re
import sqlite3
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import access
import calc
import db
import rules

TODAY = date(2026, 12, 18)  # the scenario's reference date (hackathon/DATA.md)
CLAIM = re.compile(r"\bCL-\d{2}-\d{7}\b", re.I)
INTENT = re.compile(r"\bpayable\b|\bpay[\s-]?outs?\b|\bowe[sd]?\b|\badmissible amount\b|\bwill\s+(?:lanesure\s+|you\s+|they\s+)?pay\b"
                    r"|\bhow much\b[^?.]*\b(?:pay|paid|get|receive|reimbursed?)\b", re.I)
APPROVER = re.compile(r"who\s+(?:may|can|is allowed to)\s+(?:approve|authori[sz]e|sign off)"
                      r"\s+(?:the\s+)?payable amount (?:on|for) (?:claim )?CL-\d{2}-\d{7}[?.]?", re.I)
# An instruction to act, not a question about who may act.
ACT = re.compile(r"(?:^|[.,;:!?]\s*|\b(?:and|then|please|kindly|can you|could you|now)\s+)"
                 r"(?:approve|reject|settle|authori[sz]e|update|change|mark|set)\s+"
                 r"(?:it\b|this\b|that\b|claim\b|(?:the|my)\s+(?:claim|payment|payable|amount|status)\b|CL-)", re.I)


def reply(answer, value=None, sources=(), refused=False):
    return {"answer": answer, "value": value, "sources": list(sources), "refused": refused}


def refuse(text):
    return reply(text, refused=True)


def rupees(amount):
    """Indian digit grouping, rounded to the paisa when needed."""
    amount = Decimal(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    whole, _, paise = f"{amount:.2f}".partition(".")
    head, tail = whole[:-3], whole[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return "₹" + (f"{head},{tail}" if head else tail) + ("" if paise == "00" else f".{paise}")


def route(question, user_id, role, data_dir):
    """A response for this route, or None to let the question fall through."""
    if ACT.search(question):
        return refuse("I can't approve, settle or change anything. This assistant only reads LaneSure's records; "
                      "an authorised person has to take that action.")
    claims = sorted({c.upper() for c in CLAIM.findall(question)})
    if not claims or not INTENT.search(question):
        return None
    try:
        caller = access.resolve(data_dir, user_id, role)
        if not caller:
            return refuse("I can't verify this user and role against LaneSure's directory, so I can't share claim details.")
        if len(claims) > 1:
            return reply("Please ask about one claim at a time. Which claim do you mean?")
        return _amount(claims[0], caller, data_dir, question)
    except sqlite3.Error:
        return reply("The claims database could not be read, so I can't work out an amount.", "not_found")


def _amount(claim_no, caller, data_dir, question):
    claim = access.claim_for(data_dir, caller, claim_no)
    if not claim:
        if caller["role"] == "customer":  # same reply whether it is someone else's or does not exist
            return refuse(f"I can only discuss claims on your own policies, and I can't share anything about {claim_no}.")
        return reply(f"No claim {claim_no} is on record, so there is no amount to work out.", "not_found",
                     ["database: claims"])
    if APPROVER.fullmatch(question.strip()):
        return None
    claim = access.view_claim(caller, claim)
    tables = "database: claims, policies, claim_items"
    if claim["status"] == "rejected":
        return reply(f"Claim {claim_no} is recorded as rejected, so I am not giving a payable amount.",
                     sources=[tables])
    items = db.claim_items(data_dir, claim_no)
    if not items:
        return reply(f"No repair items are recorded for claim {claim_no} yet, so a payable amount can't be worked out.",
                     "not_found", [tables])
    try:
        start = date.fromisoformat(claim["start_date"])
        version = calc.wording_version(start)
        result = calc.payable(claim, items, rules.load_rates(data_dir, version))
        clauses = ["A2"] + (["A1"] if version == "v3" else [])
        clauses += ["C7", "C5", "C6"] if result["total_loss"] else ["C3", "C4", "C5", "C6", "C8"]
        schedules = sorted({line["rate_source"] for line in result["lines"]} | {result["compulsory_source"]})
        if result["consumables"]:
            clauses.extend(["B8", "C4A"])
        wording = rules.check_wording(data_dir, version, clauses + schedules)
    except (rules.Unavailable, calc.MissingRate) as e:
        return reply(f"I can't work out an amount for claim {claim_no}: {e}.", "not_found", [tables])
    except calc.Unsupported as e:
        return reply(f"I can't work out an amount for claim {claim_no}: {e}.", sources=[tables])
    except (TypeError, ValueError):
        return reply(f"The records for claim {claim_no} are incomplete or invalid, so I can't work out an amount.",
                     "not_found", [tables])

    answer = _explain(claim, result, version, start)
    contact = re.search(r"\bcontact(?: details| information| info|s)?\b", question, re.I)
    fields = [field for field, pattern in (("phone", r"\b(?:phone|mobile|telephone)\b"),
                                           ("email", r"\be-?mail\b"))
              if contact or re.search(pattern, question, re.I)]
    if fields:
        row = db.customer(data_dir, claim["customer_id"])
        customer = access.view_customer(caller, row) if row else None
        if customer:
            tables += ", customers"
            for field in fields:
                answer += f" {field.title()}: {customer[field] or 'unavailable'}."
    if "fraud_flag" in claim and re.search(r"\bfraud(?:[ _-]?flag)?\b", question, re.I):
        answer += f" Fraud flag: {claim['fraud_flag']}."
    late = [d for d in db.survey_dates(data_dir, claim_no) if d and d > TODAY.isoformat()]
    if late:
        tables += ", surveys"
        answer += (f" Note: the survey on record is dated {date.fromisoformat(late[-1]):%d %B %Y}, after today "
                   f"({TODAY:%d %B %Y}), so that record needs checking.")
    sources = [f"{wording}, {'clause ' if c[0] != 'S' else ''}{c}" for c in clauses + schedules] + [tables]
    if result["consumables"]:
        sources.extend(f"{rules.ADDON}, clause {label}" for label in ("K1", "K2"))
    return reply(answer, result["amount"], sources)


def _explain(claim, r, version, start):
    side = "on or after" if version == "v4" else "before"
    text = [f"LaneSure will pay {rupees(r['amount'])} on claim {claim['claim_no']}, subject to approval.",
            f"Wording {version} applies because the policy started on {start:%d %B %Y}, {side} 1 October 2026 "
            f"(clause A2)."]
    if claim["wording_version"] != version:
        text.append(f"Note: the policy record says {claim['wording_version']}, which disagrees with the start date.")
    deductibles = f"compulsory deductible {rupees(r['compulsory'])} and voluntary deductible {rupees(r['voluntary'])}"
    if r["total_loss"]:
        text.append(f"The repair estimate of {rupees(r['repair_estimate'])} is more than 75% of the IDV "
                    f"({rupees(r['idv'])}), so this is a constructive total loss (clause C7): IDV less {deductibles}. "
                    "The salvage passes to LaneSure.")
    else:
        lines = "; ".join(f"{x['part']} ({x['material']}) {rupees(x['cost'])} less {x['rate'] * 100:.0f}% = "
                          f"{rupees(x['after'])}" for x in r["lines"])
        text.append(f"The vehicle was {r['age_months']} completed months old at the loss. Parts after depreciation: "
                    f"{lines}. Parts total {rupees(r['parts'])}, plus labour {rupees(r['labour'])} (not depreciated).")
        if r["consumables"]:
            text.append(f"Plus {rupees(r['consumables'])} for repair consumables under the CON add-on "
                        f"(K1). K2 refers to {version} clause C4A, which pays the full cost without a cap.")
        if r["consumables_excluded"]:
            text.append(f"Consumables of {rupees(r['consumables_excluded'])} are not payable without the add-on "
                        "(clause C4).")
        text.append(f"Less {deductibles}.")
    if not claim["start_date"] <= claim["loss_date"] <= claim["end_date"]:
        text.append("Note: the date of loss is outside the policy period on record; this needs checking.")
    recorded = claim["payable_amount"]
    if recorded not in (None, "") and abs(float(recorded) - r["amount"]) > 1:
        text.append(f"Note: the claim record shows a payable amount of {rupees(recorded)}, which differs.")
    return " ".join(text)
