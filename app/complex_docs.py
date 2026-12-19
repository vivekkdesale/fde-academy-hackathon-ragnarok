"""Claim-file evidence. Only accept verified callers from the API dispatcher."""
import re
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError

import access
import db

TODAY = date(2026, 12, 18)  # hackathon/DATA.md
DATE = r"\d{1,2}(?:st|nd|rd|th)?\s+[a-z]+\s+20\d\d"
CLAIM = r"\bCL-\d{2}-\d{7}\b"
MANUAL = "*Motor_Claims_Manual*.pdf"


def response(value, answer, *sources, refused=False):
    return dict(answer=answer, value=value, sources=list(sources), refused=refused)


def deny():
    return response(None, "I cannot disclose that information.", refused=True)


def missing(*sources):
    return response("not_found", "The available evidence does not establish this.", *sources)


def match(pattern, text):
    found = re.search(pattern, text, re.I)
    if not found:
        raise ValueError("Required evidence missing")
    return found[1]


def parse_date(text):
    text = re.sub(r"(?<=\d)(st|nd|rd|th)\b", "", text, flags=re.I)
    for fmt in ("%d %B %Y", "%d %b %Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError("Unclear date")


def read(path, media=False):
    if media:
        import evidence
        text = (evidence.audio_text if path.suffix.lower() == ".wav"
                else evidence.page_text)(path)
    else:
        text = " ".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return " ".join((text or "").split())


def one(root, pattern):
    path, = root.glob(pattern)
    return path


def linked(path, claim):
    text = read(path, True)
    if set(re.findall(CLAIM, re.sub(r"\s*-\s*", "-", text.upper()))) != {claim}:
        raise ValueError("Unverified claim reference")
    return text


def rate(root, q):
    start = TODAY if "today" in q or "current" in q else parse_date(
        match(fr"({DATE}|\d{{4}}-\d\d-\d\d|\d\d?/\d\d?/20\d\d)", q))
    addendum = one(root, "*Rate_Card_Addendum*.pdf")
    effective = parse_date(match(fr"start on or after ({DATE})", read(addendum)))
    if start >= effective:
        image = read(addendum, True)
        rate_text = match(r"plastic[^%\d]{0,50}(\d{1,3})\s*%", image)
        source = f"{addendum.name}, page 1"
    else:
        wording = one(root, "*Policy_Wording_Private_Car_v5.pdf")
        text = read(wording)
        if start < parse_date(match(fr"Effective ({DATE})", text)):
            return None
        rate_text = match(r"plastic parts (\d+)%", text)
        source = f"{wording.name}, Schedule A"
    value = rate_text + "%"
    return response(value, f"Plastic parts depreciate at {value} for a policy starting {start}.", source)


def timing(data_dir, root, claim):
    row, = db._rows(data_dir, "SELECT loss_city, loss_date, intimation_date, cause "
                    "FROM claims WHERE claim_no = ?", (claim,))
    loss = date.fromisoformat(row["loss_date"])
    delay = (date.fromisoformat(row["intimation_date"]) - loss).days
    for path in root.glob("*Circulars/*scanned*.pdf"):
        text = read(path, True)
        if row["loss_city"].lower() not in text.lower() or not row["cause"].startswith("flood"):
            continue
        compact = text.lower().replace(" ", "")
        interval = re.search(r"between(\d{1,2}[a-z]+20\d\d)and(\d{1,2}[a-z]+20\d\d)", compact)
        if not interval or "heavyrainfall" not in compact:
            continue
        start, end = (datetime.strptime(s, "%d%B%Y").date() for s in interval.groups())
        if not start <= loss <= end:
            continue
        limit = int(match(r"intimatedwithin(\d+)(?:calendar)?days", compact))
        if delay < 0:
            return missing()
        surveys = db._rows(data_dir, "SELECT remarks FROM surveys WHERE claim_no = ?", (claim,))
        conflict = row["cause"].startswith("flood") and any(
            "collision" in (s["remarks"] or "").lower() for s in surveys)
        note = " The survey reports collision while the claim records flood. Verify the cause." if conflict else ""
        value = "yes" if delay <= limit else "no"
        return response(value, f"{value.title()}, assuming heavy rainfall caused the loss. Intimated after {delay} days against a "
                        f"{limit}-day relief period.{note}", f"{path.name}, paragraph 2",
                        "database: claims, surveys")
    return missing()


def field(root, claim, referral):
    path = one(root, "*Field_Notes/*" + claim[3:] + "*.jpg")
    text = linked(path, claim)
    line = match(r"odometer(.{1,100}?)(?:high use|damage|$)", text)
    # Handwriting OCR may join struck ink to the initialled Indian-grouped numeral.
    corrected = re.search(r"(\d{1,2}(?:,\d\d)+,\d{3})\s*[a-z]{2}\s*(?:<-|$)", line, re.I)
    if corrected:
        km = int(corrected[1].replace(",", ""))
    else:
        reading, = re.findall(r"\b\d[\d,]{3,}\b", line)
        km = int(reading.replace(",", ""))
    manual = one(root, MANUAL)
    rules = read(manual)
    sources = [f"{path.name}, odometer", f"{manual.name}, sections 4.6 and 4.8"]
    if referral:
        limit = int(match(r"4\.6 .*?exceeds ([\d,]+) km", rules).replace(",", ""))
        if km <= limit:
            return missing(*sources)
        return response("yes", f"Refer to a Claims Manager before assessment. "
                        f"{km:,} km exceeds {limit:,} km.", *sources)
    return response(str(km), f"The field note records {km:,} km.", *sources)


def chat(root, claim, survey):
    path = one(root, "*Chats/*" + claim + "*.png")
    text = linked(path, claim)
    clock = match(r"(?:around|about|at|loss time:?)\s+(\d\d?:\d\d\s*[ap]m)\b", text)
    time = datetime.strptime(clock.replace(" ", ""), "%I:%M%p")
    value = time.strftime("%I:%M %p").lower().lstrip("0")
    source = f"{path.name}, customer message"
    if not survey:
        return response(value, f"The customer reported the loss around {value}.", source)
    manual = one(root, MANUAL)
    rules = read(manual)
    night = re.search(r"1\.16 Night-time loss: .*?between (\d+ [AP]M) and (\d+ [AP]M)", rules)
    if night and "4.7 A night-time loss" in rules:
        start, end = (datetime.strptime(x, "%I %p").hour for x in night.groups())
        if time.hour >= start or time.hour < end:
            return response("yes", f"The {value} loss requires a physical survey regardless "
                            "of estimate.", source, f"{manual.name}, sections 1.16 and 4.7")
    return missing(source)


def call_text(path, claim, staff_data=None):
    """Normalize common spoken digit sequences without inferring absent digits."""
    text = read(path, True)
    words = "zero one two three four five six seven eight nine".split()
    numbers = {word: str(i) for i, word in enumerate(words)}
    numbers["oh"] = "0"
    text = re.sub(r"\b(?:" + "|".join(numbers) + r")\b",
                  lambda m: numbers[m[0].lower()], text, flags=re.I)
    text = re.sub(r"\bC[ .-]*L[ .,-]*(\d[ .,-]*\d)[ .,-]*((?:\d[ .,-]*){6}\d)(?!\d)",
                  lambda m: f"CL-{digits(m[1])}-{digits(m[2])}", text, flags=re.I)
    references = set(re.findall(CLAIM, text.upper()))
    if not references and staff_data:
        # A speech model can drop one padding zero ("CL-26003158"). Accept only the claim asked about.
        short = set(re.findall(r"\bCL[ .-]*(\d{2})[ .-]*(\d{6})(?!\d)", text, re.I))
        if len(short) == 1:
            year, number = short.pop()
            if claim == f"CL-{year}-0{number}":
                references = {claim}
    if references != {claim}:
        if not staff_data or len(references) != 1:
            return ""
        heard = references.pop()
        # Only repair one misheard zero in leading padding. Never redirect a
        # valid reference or choose between multiple matching claim numbers.
        padding = len(claim[6:]) - len(claim[6:].lstrip("0"))
        differences = [i for i, pair in enumerate(zip(heard, claim)) if pair[0] != pair[1]]
        if (len(differences) != 1 or not 6 <= differences[0] < 6 + min(padding, 3)
                or db.claim_with_policy(staff_data, heard)):
            return ""
        matches = db._rows(staff_data, "SELECT claim_no FROM claims WHERE claim_no LIKE ?",
                           (heard[:6] + "___" + heard[-4:],))
        if matches != [{"claim_no": claim}]:
            return ""
    text = re.sub(r"([a-z]+) (\d{1,2})(?:st|nd|rd|th)?,? (20\d\d)\b",
                  r"\2 \1 \3", text, flags=re.I)
    return text


def registration_date(text):
    registration = re.search(
        r"register\w*\b.{0,90}?(?:complain\w*|grievance).{0,80}?\btoday\b"
        r"[\s.,:-]+([a-z]+)[,\s]+(?:the )?(\d{1,2})(?:st|nd|rd|th)?"
        r"\s+(?:of )?([a-z]+)(?:,?\s+(20\d\d))?", text, re.I)
    if registration:
        weekday, day, month, year = registration.groups()
        recorded = parse_date(f"{day} {month} {year or TODAY.year}")
        if not year and recorded > TODAY:
            recorded = recorded.replace(year=TODAY.year - 1)
        if recorded.strftime("%A").lower() != weekday.lower():
            raise ValueError("Inconsistent registration weekday")
        return recorded
    recorded, = re.findall(fr"{DATE}|20\d\d-\d\d-\d\d", text, re.I)
    return parse_date(recorded)


def complaint(root, claim, staff_data=None):
    for path in root.glob("*Recordings/*.wav"):
        text = call_text(path, claim, staff_data)
        if not re.search(r"complain|grievance", text, re.I):
            continue
        recorded = registration_date(text)
        policy = one(root, "*Grievance_Redressal_Policy*.pdf")
        days = int(match(r"R2 .*?resolves it within (\d+) days", read(policy)))
        due = recorded + timedelta(days=days)
        return response(due.isoformat(), f"Resolve by {due}, {days} days after the call.",
                        f"{path.name}, recorded complaint", f"{policy.name}, R2",
                        f"{one(root, MANUAL).name}, section 11.2")
    return missing()


def digits(text):
    return re.sub(r"\D", "", text)


def letter(root, data_dir, claim, caller, identity):
    path = one(root, "*Letters/*" + claim + "*.pdf")
    text = linked(path, claim)
    sources = [f"{path.name}, page 1", f"{one(root, MANUAL).name}, sections 9.4 to 9.6"]
    if identity:
        aadhaar = digits(match(r"aadhaar\D{0,25}(\d{4}[ -]?\d{4}[ -]?\d{4})\b", text))
        mobile = digits(match(r"(?:mobile|phone)\s*:\D{0,20}((?:\+91[ -]?)?0?\d{5}[ -]?\d{5})\b", text))
        return response(None, f"Aadhaar ending {aadhaar[-4:]}, mobile ending {mobile[-4:]}.",
                        *sources)
    row = db.claim_with_policy(data_dir, claim)
    if not row:
        return deny()
    if caller["role"] == "customer" and row["customer_id"] != caller["id"]:
        owner = db.customer(data_dir, row["customer_id"])
        person = db.customer(data_dir, caller["id"])
        if not owner or not person:
            return deny()
        compact = re.sub(r"\s+", "", text.lower())
        name = re.escape(person["full_name"].lower().replace(" ", ""))
        signer = re.escape(owner["full_name"].lower().replace(" ", ""))
        phone = digits(person["phone"])[-10:]
        signed = re.search(fr"(?:signedby|signed|signature|yoursfaithfully)\W+"
                           fr"[a-z]{{3,35}}{signer}(?:fictional|$)", compact)
        delegate = re.search(fr"iauthori[sz]e(?:my[a-z]+,)?(?:mr|mrs|ms)?\.?{name}"
                             fr"\(mobile:?((?:\+91)?0?\d{{10}})\)", compact)
        if (not signed or not delegate or len(phone) != 10 or
                phone != delegate[1][-10:] or "status" not in compact):
            return deny()
    return response(row["status"], f"The claim status is {row['status']}.", *sources,
                    "database: claims, policies, customers")


def route(question, caller, data_dir):
    q = question.lower()
    root = Path(data_dir) / "documents"
    if not caller or caller.get("role") not in access.STAFF_ROLES | {"customer"}:
        return deny()
    if re.search(r"\bsiu\b|special investigation", q):
        return missing() if caller["role"] == "claims_manager" else deny()
    identity = bool(re.search(r"aadhaar|aadhar|mobile|phone", q))
    authorization = bool(re.search(r"authori[sz]|written permission", q)
                         and (identity or "status" in q))
    try:
        if re.search(r"plastic|bumper", q) and "depreciat" in q and "cl-" not in q:
            return rate(root, q)
        claims = set(re.findall(CLAIM, question.upper()))
        if not claims:
            return deny() if authorization else None
        if len(claims) != 1:
            return deny() if authorization else None
        claim = claims.pop()
        if authorization and not identity:
            return letter(root, data_dir, claim, caller, False)
        topics = r"fax|intimat|odometer|refer|escalat|chat|physical survey|recorded|helpline|recording"
        if not authorization and not re.search(topics, q):
            return None
        if not access.claim_for(data_dir, caller, claim):
            return deny() if caller["role"] == "customer" else missing()
        if authorization:
            return letter(root, data_dir, claim, caller, True)
        if "fax" in q:
            return missing()
        if "intimat" in q and re.search(r"on time|late|timely|within|delay", q):
            return timing(data_dir, root, claim)
        referral = bool(re.search(r"refer|escalat", q) and "manager" in q)
        if "odometer" in q or referral:
            return field(root, claim, referral)
        if ("chat" in q and re.search(r"time|when|hour", q)) or "physical survey" in q:
            return chat(root, claim, "physical survey" in q)
        if re.search(r"recorded|helpline|recording", q) and re.search(r"complain|grievance", q):
            return complaint(root, claim, data_dir if caller["role"] in access.STAFF_ROLES else None)
    except (ValueError, OSError, ImportError, RuntimeError, sqlite3.Error, PyPdfError):
        if authorization and caller["role"] == "customer":
            return deny()
        return missing()
    return None
