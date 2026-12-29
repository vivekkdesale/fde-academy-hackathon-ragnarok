"""Local, authority-filtered claims clauses. No customer records in the index."""
import re
import sqlite3
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from pypdf import PdfReader
from rank_bm25 import BM25Okapi

import db

TODAY = date(2026, 12, 18)
STAFF = {"claims_executive", "claims_manager"}
WORDINGS = ("02_Policy_Wording_Private_Car_v3.pdf", "01_Policy_Wording_Private_Car_v4.pdf",
            "15_Policy_Wording_Private_Car_v5.pdf")
ADDON = "03_Addon_Covers_Wording.pdf"
MANUAL = "16_Motor_Claims_Manual_2026.pdf"
SOP = "04_Claims_Desk_SOP.docx"
DAY = r"\d{1,2} [A-Za-z]+ \d{4}"


def reply(value, answer, *sources, refused=False):
    return dict(answer=answer, value=value, sources=list(sources), refused=refused)


def missing():
    return reply("not_found", "I couldn't verify that from the available claims documents.")


def denied():
    return reply(None, "I can't provide that information.", refused=True)


def day(s):
    return datetime.strptime(s, "%d %B %Y").date()


def amount(s):
    return int(s.replace(",", ""))


@lru_cache(maxsize=64)
def _read(path, modified, size):
    if path.suffix == ".docx":
        with ZipFile(path) as archive:
            root = ElementTree.fromstring(archive.read("word/document.xml"))
        return "\n".join("".join(p.itertext()) for p in root.findall(".//{*}p"))
    return "\n".join(p.extract_text() for p in PdfReader(path).pages)


def document(path):
    stat = path.stat()
    try:
        return _read(path, stat.st_mtime_ns, stat.st_size)
    except Exception as error:
        raise ValueError("Unreadable source") from error


def wording(root, start=TODAY):
    for name in reversed(WORDINGS):
        text = document(root / name)
        since = day(re.search(r"A2 A policy that commenced before (" + DAY + ")",
                              " ".join(text.split())).group(1))
        if start >= since:
            return name, text
    raise ValueError("No applicable version")


def clauses(text):
    parts = re.split(r"(?m)^([A-Z]\d+|\d+\.\d+|Schedule [A-Z]):?\s+", text)
    index = {}
    for key, body in zip(parts[1::2], parts[2::2]):
        # Later table references and proposals must not overwrite the operative clause.
        index.setdefault(key, " ".join(body.split()))
    return index


def tokens(text):
    return [word.rstrip("s") for word in re.findall("[a-z]+", text.lower()) if len(word) > 3]


def ranked(question, index, aliases="", k=5):
    """Return descending (clause, score) pairs from already-permitted clauses."""
    if not index:
        return []
    model = BM25Okapi([tokens(body) or ["_"] for body in index.values()])
    scores = model.get_scores(tokens(question + " " + aliases))
    return sorted(((label, float(score)) for label, score in zip(index, scores)
                   if score > 0.1), key=lambda item: -item[1])[:k]


def towing(q, index):
    cities = re.search(r"area: ([^.]+)", index["1.14"])[1].lower()
    locations = re.split(", | and ", cities)
    metro = any(re.search(r"\b" + re.escape(city) + r"\b", q) for city in locations)
    placed = metro or re.search(r"\b(in|near|inside|outside|within|at|non.metro)\b", q)
    if not placed and not re.search(r"limit|most|maxim|how much|reimburs|pay|cap\b", q):
        return None  # not a rupee question (what a bill must show, and so on): general search
    rates = re.findall(r"₹([\d,]+) per claim", index["7.3"])

    def outside():
        amendments = re.findall(
            r"E-\s*(\d+) 7.3 Towing outside a Metro City[^₹]*₹([\d,]+)[^.]*\."
            r"[^.]*\. (" + DAY + r") Approved", index["annex"])
        active = [(day(dt), code, rate) for code, rate, dt in amendments if day(dt) <= TODAY]
        _, code, rate = max(active)
        return amount(rate), ", Annexure C E-" + code

    cite = MANUAL + ", sections 7.3 and 1.14"
    if not placed:  # a limit with no place: give both, rather than ask
        far, extra = outside()
        near = amount(rates[0])
        return reply(None, f"The towing reimbursement limit is ₹{near:,} per claim inside a metro "
                     f"city and ₹{far:,} per claim outside one.", cite + extra)
    metro = metro and not re.search("outside|non.metro|near", q)
    value = amount(rates[0])
    if not metro:
        value, extra = outside()
        cite += extra
    return reply(value, f"The towing reimbursement limit is ₹{value:,} per claim.", cite)


def _answer(q, caller, data_dir, topic):
    root = Path(data_dir) / "documents"
    sources = []
    start = TODAY
    policies = set(re.findall(r"\bls-pc-\d{2}-\d{6}\b", q))
    if "ls-pc" in q:
        if len(policies) != 1:
            return denied()
        sql = "SELECT start_date, wording_version FROM policies WHERE policy_no = ?"
        params = (policies.pop().upper(),)
        if caller["role"] == "customer":
            sql += " AND customer_id = ?"
            params += (caller["id"],)
        row = db._one(data_dir, sql, params)
        if not row:
            return denied()
        start = date.fromisoformat(row["start_date"])
        sources.append("database: policies")
    if topic in ("tow", "updates") and caller["role"] not in STAFF:
        return denied()
    if topic == "updates":
        sop = " ".join(document(root / SOP).split())
        section, period = re.search(r"(\d+)\. Turnaround and updates.*?Update the customer "
                                    r"at least every (\d+ \w+)", sop).groups()
        return reply(period, f"Update the customer at least every {period} while open.",
                     SOP + ", section " + section)
    if topic in ("rc", "tow"):
        text = document(root / MANUAL)
        index = clauses(text)
        if caller["role"] == "customer":
            index = {key: body for key, body in index.items() if key.startswith("3.")}
        if topic == "tow":
            if "7.3" not in dict(ranked(q, index, "towing reimburses metro city")):
                return missing()
            index["annex"] = " ".join(text.split())
            return towing(q, index)
        if "3.4" in dict(ranked(q, index, "registration certificate digilocker")):
            body = index["3.4"]
            if "DigiLocker" in body and "certified copy" in body:
                return reply(None, "Use the RC in your DigiLocker account or a certified copy "
                             "from the registering authority.", MANUAL + ", section 3.4")
        return missing()
    name, text = wording(root, start)
    if sources and not name.endswith(str(row["wording_version"]) + ".pdf"):
        return missing()
    index = clauses(text)
    if topic == "report":
        if "F1" in dict(ranked(q, index, "intimate within loss helpline")):
            period = re.search(r"within (\d+ (?:hours|days)) of the loss", index["F1"])[1]
            return reply(period, f"Report an own-damage claim within {period} of the loss.",
                         name + ", clause F1", *sources)
    if topic == "bonus":
        if "G2" in dict(ranked(q, index, "slab renewal NCB")) and "renewal is nil" in index["G2"]:
            return reply("no", "A paid own-damage claim resets the next renewal's bonus to nil.",
                         name + ", clause G2", *sources)
    if topic == "engine":
        addon = clauses(document(root / ADDON))
        if ("P1" in dict(ranked(q, addon, "water entering engine hydrostatic"))
                and "water entering" in addon["P1"] and "deductibles" in addon["P2"]
                and not re.search(r"₹|rupees|limit\b|cap\b", addon["P1"] + addon["P2"], re.I)):
            return reply("no", "Engine Protect specifies no separate rupee cap for water entry. "
                         "Policy depreciation and deductibles still apply.", ADDON + ", P1 and P2")
    if topic == "parts":
        material = re.search(r"tyre|tire|tube|batter|fib(?:re|er)glass|spoiler", q)[0]
        fibre = material.startswith("fib") or material == "spoiler"
        pattern = "Fibreglass components" if fibre else "Tyres, tubes and batteries"
        if "Schedule A" not in dict(ranked(q, index, pattern)):
            return missing()
        rate = re.search(pattern + r"\s+(\d+%)", index["Schedule A"], re.I)[1]
        if not fibre and re.search(r"nil dep|zero dep|\bzd\b", q):
            addon = clauses(document(root / ADDON))
            if "N2" not in dict(ranked(q, addon, pattern)):
                return missing()
            if "not covered" not in addon["N2"] or "Schedule A" not in addon["N2"]:
                return missing()
            value = "no" if re.search("remove|waive|eliminate", q) else rate
            return reply(value, f"Nil Dep excludes tyres, tubes and batteries. Depreciation is {rate}.",
                         ADDON + ", N2", name + ", Schedule A", *sources)
        return reply(rate, f"Depreciation is {rate}.", name + ", Schedule A", *sources)
    return missing()


TOPICS = {
    "rc": r"\brc\b(?!-\d)|registration certificate",
    "tow": r"\btow(?:ing|ed)?\b|flatbed|hauled",
    "updates": r"update.*customer|customer.*update",
    "bonus": r"no.claim bonus|\bncb\b",
    "engine": r"engine protect.*(?:cap|limit)|(?:cap|limit).*engine protect",
    "parts": r"(?:tyre|tire|tube|batter|fib(?:re|er)glass|spoiler)",
    "report": r"^(?!.*\b(?:theft|stolen|burgl\w+)\b).*(?:intimat|report.*claim|claim.*report|notify.*loss)",
}


def route(question, caller, data_dir):
    q = question.lower()
    if re.search(r"\bcl-\d{2}-\d{7}\b", q):
        return None
    if re.search(r"hospitali[sz]|\bev\b|electric(?:al)?(?:ly)? powered|fully electric|electric (?:car|vehicle)|electric.*deductible", q):
        return missing()
    topic = next((key for key, pattern in TOPICS.items() if re.search(pattern, q)), None)
    if topic == "parts" and not re.search(r"depreci|nil dep|zero dep|katega|\bzd\b", q):
        return None
    if not topic:
        return None
    if caller.get("role") not in STAFF | {"customer"}:
        return denied()
    try:
        return _answer(q, caller, data_dir, topic)
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, sqlite3.Error):
        return missing()
