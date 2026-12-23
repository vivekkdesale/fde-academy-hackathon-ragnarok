"""Read-only counts, status and field-level claim lookups."""
import re

import access
import db
from payable import INTENT, refuse, reply


def _count(question, caller, data_dir):
    if re.search(r"fraud|flag", question, re.I):  # includes "unflagged"
        return None  # this counter knows nothing about flags, so it must not answer a question that names one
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


# Fraud flags: the database column only. The password-protected SIU report is never opened, and questions
# about the rules or the reason for a flag are left to the other handlers.
FLAG = re.compile(r"\bfraud(?:[ _-]?flag(?:s|ged)?)?\b|\bflagged\b", re.I)
NOT_A_FLAG_LOOKUP = re.compile(r"\bsiu\b|investigat|\b(?:why|when|should|raised?|signals?|rules?|criteria|reasons?)\b", re.I)
FLAG_WORDS = set("""a an the of on in for to and or is are was were be been do does did have has there any all me us our
we i can you please show list give tell what which how many much number count total currently now so far with as
claims claim fraud flag flags flagged open closed settled rejected approved assessed surveyed intimated referred
status their them those these this that it my whether if kya hai""".split())


# The same requests in other words, including Hinglish.
ALT_WORDS = FLAG_WORDS | set("""fraudulent suspicious suspect case cases wale waale dikhao dikhaiye batao bataiye
kaunse kaun konse sa se kitne hain saare sabhi mujhe koi its also then payable amount""".split())
STATES = {"open", "closed", "settled", "rejected", "approved", "assessed", "surveyed", "intimated", "referred"}
SUSPECT = re.compile(r"\b(?:fraud|fraudulent|suspicious|suspect|flagged)\b", re.I)
REFERS_BACK = re.compile(r"\b(?:it|that claim|this claim|the claim)\b", re.I)


def refers_back_to_flag(question):
    """"Is it flagged?" after a claim was discussed. Only a short, plain question of that kind."""
    q = question.lower()
    return bool(SUSPECT.search(q) and REFERS_BACK.search(q) and not NOT_A_FLAG_LOOKUP.search(q)
                and not set(re.findall(r"[a-z]+", q)) - ALT_WORDS and not re.search(r"\d", q))


def _reword(question, data_dir):
    """"show me fraud cases", "suspicious claims" or "fraud wale claims dikhao", said the usual way. A question
    with any other word in it is returned unchanged, so policy questions about fraud are not turned into lists."""
    q = question.lower()
    if not re.search(r"\b(?:fraud|fraudulent|suspicious|suspect)\b", q) or NOT_A_FLAG_LOOKUP.search(q):
        return question
    numbers = access.CLAIMS.findall(question.upper())
    cities = [c for c in db.loss_cities(data_dir) if c and re.search(rf"\b{re.escape(c.lower())}\b", q)]
    rest = access.CLAIMS.sub(" ", question.upper()).lower()
    words = re.findall(r"[a-z]+", rest)
    other = set(words) - ALT_WORDS - {w for c in cities for w in c.lower().split()}
    if (other or re.search(r"\d", rest) or len(numbers) > 1 or len(cities) > 1
            or re.search(r"\b(?:status|payable|amount)\b", q)
            or any(c.isalpha() and not c.isascii() for c in question)):
        return question
    if numbers:
        return f"Is claim {numbers[0]} flagged for fraud?"
    if re.search(r"\bmy claim\b", q):
        return "Is my claim flagged for fraud?"
    if not re.search(r"\b(?:claims|cases|kitne)\b|\b(?:which|any) (?:claim|case)\b|\bhow many\b", q):
        return question
    states = [w for w in words if w in STATES]
    return " ".join(["which", *states, "claims flagged for fraud"]) + (f" in {cities[0]}" if cities else "") + "?"


def _flags(question, caller, data_dir):
    """Answers only a plain fraud-flag lookup: every word must belong to one. Anything more (a condition, a
    negation, another subject) is left to the other handlers, which never count flags."""
    q = question.lower()
    if not FLAG.search(q) or NOT_A_FLAG_LOOKUP.search(q):
        return None
    numbers = set(access.CLAIMS.findall(question.upper()))
    if numbers and re.search(r"\b(?:status|phone|mobile|e-?mail|payable|amount|paid|remarks?)\b", q):
        return None  # another field is asked too: the field handler answers both, under the same access rule
    listing = not numbers and re.search(r"\bclaims\b|\bhow many\b|\b(?:which|any) claim\b", q)
    own = caller["role"] == "customer" and re.search(r"\bclaim\b", q)
    if not (numbers or listing or own):
        return None
    cities = [c for c in db.loss_cities(data_dir) if c and re.search(rf"\b{re.escape(c.lower())}\b", q)]
    rest = access.CLAIMS.sub(" ", question.upper()).lower()
    words = set(re.findall(r"[a-z]+", rest)) - {w for c in cities for w in c.lower().split()}
    plain = not (words - FLAG_WORDS or re.search(r"\d", rest)
                 or any(c.isalpha() and not c.isascii() for c in question))
    if not (plain or "fraud" in q):
        return None
    if caller["role"] != "claims_manager":
        return refuse("Only a claims manager can access that field.")
    if not plain or len(numbers) > 1 or len(cities) > 1:
        return None
    if numbers:
        number = numbers.pop()
        row = access.claim_for(data_dir, caller, number)
        if not row:
            return None
        flagged = bool(row["fraud_flag"])
        text = (f"Yes, claim {number} is flagged for fraud." if flagged
                else f"No, claim {number} is not flagged for fraud.")
        return reply(text, "yes" if flagged else "no", ["database: claims"])
    named = words & {"open", "closed", "settled", "rejected", "approved", "assessed", "surveyed", "intimated",
                     "referred"}
    if len(named) > 1:
        return reply("Please ask about one claim status at a time.")
    closed = ("settled", "rejected")
    rows = db.flagged_claims(data_dir, cities[0] if cities else None)
    label = ""
    if named:
        state = named.pop()
        keep = {"open": lambda s: s not in closed, "closed": lambda s: s in closed}.get(state, lambda s: s == state)
        rows = [r for r in rows if keep(r["status"])]
        label = state + " "
    where = f" in {cities[0]}" if cities else ""
    lead = f"{len(rows)} {label}claims{where} are flagged for fraud"
    if not label:
        lead += f", {sum(1 for r in rows if r['status'] not in closed)} of them open"
    listed = " The claims: " + ", ".join(f"{r['claim_no']} ({r['status']})" for r in rows) + "." if rows else ""
    return reply(lead + "." + listed, len(rows), ["database: claims"])


def route(question, caller, data_dir):
    flags = _flags(_reword(question, data_dir), caller, data_dir)
    if flags is not None:
        return flags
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
    numbers = set(access.CLAIMS.findall(question.upper()))
    plain_words = not set(re.findall(r"[a-z]+", access.CLAIMS.sub(" ", question.upper()).lower())) - ALT_WORDS
    fraud = re.search(r"\bfraud(?:[ _-]?flag)?\b", q) or (
        numbers and plain_words and FLAG.search(q) and not NOT_A_FLAG_LOOKUP.search(q))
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
            values["Fraud flag"] = "yes" if claim["fraud_flag"] else "no"
        elif not values:
            return refuse("Only a claims manager can access that field.")
    if not values:
        return reply("The requested field is unavailable.", "not_found", [tables])
    answer = " ".join(f"{key}: {value}." for key, value in values.items())
    return reply(f"Claim {number}. {answer}", next(iter(values.values())), [tables])
