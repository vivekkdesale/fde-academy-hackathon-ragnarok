"""Finance extensions for verified callers."""
import re
import sqlite3
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile, BadZipFile

from openpyxl import load_workbook

import access
import calc
import db
import payable
import rules
from payable import reply, refuse, rupees

CARD = "26_Labour_Rate_Card_2026.xlsx"
V5 = "15_Policy_Wording_Private_Car_v5.pdf"
SOP = "04_Claims_Desk_SOP.docx"
MANUAL = "16_Motor_Claims_Manual_2026.pdf"
NORTH = "29_Regional_Memos/Memo_NR-2_2026-14_Delhi_NCR.pdf"
MONEY = r"(?:₹|Rs\.?|INR)\s*([\d,]+)"


def require(pattern, text):
    match = re.search(pattern, text, re.I)
    if not match:
        raise rules.Unavailable("Missing evidence")
    return match


def number(pattern, text):
    return int(require(pattern + MONEY, text)[1].replace(",", ""))


def document(root, name):
    return " ".join(rules._document_text(root, name).split())


def scan(root, code):
    from evidence import page_text
    name = f"Circular_LS-CL-2026-{code}_scanned.pdf"
    path = Path(root) / "documents" / "10_Circulars" / name
    return name, re.sub(r"[\s₹]", "", page_text(path))


def scan_date(value):
    return datetime.strptime(value, "%d%B%Y").date()


def west_limits(page):
    # OCR may mix dots and commas as thousands separators. The boundary appears twice.
    limits = require(r"Executiveapprovesapayableamountupto(?:Rs\.?)?([\d,.]+)"
                     r"Apayableamountabove(?:Rs\.?)?([\d,.]+)andupto(?:Rs\.?)?([\d,.]+)"
                     r"isapprovedbyaClaimsManager", page)
    low, repeated, high = (int(re.sub(r"[,.]", "", v)) for v in limits.groups())
    if low != repeated or not 0 < low < high:
        raise rules.Unavailable("Conflicting approval thresholds")
    return low, high


def labour(root, garage, question):
    row = db._one(root, "SELECT city_tier FROM garages WHERE garage_id = ?", (garage,))
    if not row:
        return reply("Garage not found.", "not_found", ["database: garages"])
    tier = f"Tier {row['city_tier']}"
    try:
        book = load_workbook(Path(root) / "documents" / CARD, data_only=False)
    except Exception as exc:
        raise rules.Unavailable(CARD) from exc
    rates = book["Rates_2026"]
    factors = book["Multipliers"]
    column = next(c.column for c in rates[1] if str(c.value).startswith(tier + " "))
    index = next(c.row for c in factors["A"] if c.value == tier)
    for cell in rates["A"][1:]:
        if not cell.value or cell.value.lower() not in question.lower():
            continue
        formula = rates.cell(cell.row, column)
        if formula.value != f"=ROUND(C{cell.row}*Multipliers!$B${index},0)":
            raise rules.Unavailable(CARD)
        base = Decimal(str(rates.cell(cell.row, 3).value))
        factor = Decimal(str(factors.cell(index, 2).value))
        amount = int((base * factor).quantize(Decimal(1), rounding=ROUND_HALF_UP))
        return reply(f"{cell.value} at {garage} ({tier}) costs {rupees(amount)} "
                     f"{rates.cell(cell.row, 2).value} at {rupees(base)} × {factor}.", amount,
                     [f"{CARD}, Rates_2026!{formula.coordinate} and Multipliers!B{index}", "database: garages"])
    return reply("Which labour operation do you mean?")


def consumables(root, question):
    if re.search(r"\b(?:without|no|does not have|doesn't have)\s+(?:the )?consumables", question, re.I):
        return None
    when = re.search(r"\b(?:started|commenced|issued|start date)(?: on)?\s+"
                     r"(\d{4}-\d\d-\d\d|\d{1,2} [a-z]+ \d{4})", question, re.I)
    if not when or not re.search(MONEY, question, re.I):
        return reply("Please provide the policy start date and consumables cost in rupees.")
    raw = when[1]
    start = date.fromisoformat(raw) if "-" in raw else datetime.strptime(raw, "%d %B %Y").date()
    amount = number("", question)
    if start >= calc.V5_FROM:
        name = V5
        text = document(root, name)
        require("A1 .*?on or after 15 December 2026", text)
        require(r"K1 .*?admissible own.damage repair.*?K2 .*?C4A", document(root, rules.ADDON))
        cap = require(r"C4A Under the Consumables add.on,[^.]*?up to " + MONEY + " per claim", text)
        limit = int(cap[1].replace(",", ""))
        detail = f"The per-claim limit is {rupees(limit)}."
        amount = min(amount, limit)
    else:
        name = rules.check_wording(root, calc.wording_version(start), ["A2", "C4A"])
        detail = "Eligible consumables are paid in full."
    return reply(f"With Consumables cover, {rupees(amount)} is payable for an admissible repair. {detail}",
                 amount, [f"{name}, clauses A1, A2 and C4A", f"{rules.ADDON}, clauses K1 and K2"])


def nil_depreciation(root, claim, reported, addon):
    require(r"N1 .*?will not deduct depreciation.*?N2 Tyres, tubes and batteries.*?"
            r"N3 .*?first two own.damage claims intimated.*?rejected is not counted.*?"
            r"N4 .*?not more than 5 years.*?N5 .*?deductibles", addon)
    registered = date.fromisoformat(claim["registration_date"])
    start = date.fromisoformat(claim["start_date"])
    years = start.year - registered.year
    if (years, start.month, start.day) > (5, registered.month, registered.day):
        raise rules.Unavailable("Check add-on eligibility")
    history = db._rows(root, "SELECT intimation_date FROM claims WHERE policy_no = ? "
                       "AND status <> 'rejected' AND claim_no <> ? AND intimation_date BETWEEN ? AND ?",
                       (claim["policy_no"], claim["claim_no"], claim["start_date"], reported))
    earlier = sum(r["intimation_date"] < reported for r in history)
    if earlier < 2 <= len(history):
        raise rules.Unavailable("Same-day intimation order unknown")
    available = earlier < 2
    note = "Nil Depreciation applies except to tyres, tubes and batteries." if available else (
        "The first two claims used the Nil Depreciation allowance, so Schedule A applies in full.")
    return available, f"{earlier} earlier non-rejected claims by intimation date (N3). {note}"


def region(manual, label, city):
    cities = require(r"Region " + label + r": The claims region made up of ([^.]+)", manual)[1]
    return city in re.split(r", | and ", cities)


def approval(root, result, details, flood, sources):
    with ZipFile(Path(root) / "documents" / SOP) as archive:
        xml = ElementTree.fromstring(archive.read("word/document.xml"))
    text = " ".join("".join(p.itertext()) for p in xml.findall(".//{*}p"))
    executive = number(r"Claims Executive approves a payable amount up to ", text)
    manager = number(r"Claims Manager approves up to ", text)
    require("Head of Claims approves anything above that, and every constructive total loss", text)
    sources.append(f"{SOP}, section 5")
    note = ""
    if flood:
        manual = document(root, MANUAL)
        sources.append(f"{MANUAL}, 1.23, 1.24 and 8.1–8.3")
        reported = date.fromisoformat(details["intimation_date"])
        if region(manual, "West-3", details["loss_city"]):
            name, page = scan(root, 44)
            dates = require(r"Date:(\d+[a-z]+\d{4}).*?West-3.*?onorafter\.?(\d+[a-z]+\d{4})"
                            r"andbefore(\d+[a-z]+\d{4}).*?approvalmadeonorafteritsdate", page)
            effective, start, end = map(scan_date, dates.groups())
            if start <= reported < end and payable.TODAY >= effective:
                executive, manager = west_limits(page)
                sources.insert(0, f"{name}, page image, paragraph 2 (approval limits), "
                                  "paragraph 4 (effective date), paragraph 1 (scope)")
                note = (f" West-3 flood approvals from {effective} use the signed page image."
                        " The text layer conflicts.")
            else:
                sources.append(f"{name}, page image, paragraphs 1 and 4 (applicability)")
        elif region(manual, "North-2", details["loss_city"]) and reported >= date(2026, 12, 1):
            executive = number(r"Executive may approve a payable amount up to ", document(root, NORTH))
            sources.append(f"{NORTH}, paragraphs 1–3")
    amount = result["amount"]
    if result["total_loss"] or amount > manager:
        role = "Head of Claims"
    elif amount > executive:
        role = "Claims Manager"
    else:
        role = "Claims Executive"
    return reply(f"{role} approval is required for {rupees(amount)}. Executive limit {rupees(executive)}, "
                 f"manager limit {rupees(manager)}. All constructive total losses go to the Head of Claims.{note}",
                 role.lower(), sources)


def claim_answer(root, caller, claim_no, authority):
    claim = access.claim_for(root, caller, claim_no)
    if not claim:
        if caller["role"] == "customer":
            return refuse("I can only discuss claims on your own policies.")
        return reply("Claim not found.", "not_found", ["database: claims"])
    claim = access.view_claim(caller, claim)
    addons = {a.strip() for a in (claim["addons"] or "").split(",")}
    engine = claim["cause"] == "flood_engine"
    if not authority and "ZD" not in addons and not engine:
        return None
    if claim["status"] == "rejected":
        return reply("The claim is rejected.", sources=["database: claims"])
    details = db._one(root, "SELECT intimation_date, loss_city FROM claims WHERE claim_no = ?", (claim_no,))
    items = db.claim_items(root, claim_no)
    start = date.fromisoformat(claim["start_date"])
    loss = date.fromisoformat(claim["loss_date"])
    reported = date.fromisoformat(details["intimation_date"])
    version = calc.wording_version(start)
    if not items or not start <= loss <= date.fromisoformat(claim["end_date"]) or reported < loss:
        raise rules.Unavailable("Incomplete claim")
    sources = ["database: claims, policies, claim_items"]
    notes = []
    zd = None
    clauses = ["A2", "C5", "C6", "Schedule B"]
    if engine or "ZD" in addons:
        addon = document(root, rules.ADDON)
    if engine:
        if "EP" not in addons:
            return reply("Engine Protect is absent. The admissible repair scope needs review.",
                         "not_found", sources)
        require(r"P1 .*?water entering it.*?E4.*?P2 Depreciation", addon)
        clauses.append("E4")
        notes.append("Engine Protect covers water ingress with normal depreciation and deductibles.")
        sources.append(f"{rules.ADDON}, clauses P1–P2")
    flood = claim["cause"].startswith("flood")
    if flood and (reported - loss).days > 2:
        name, page = scan(root, 41)
        sources.append(f"{name}, page image paragraphs 1–4")
        dates = require(r"between(\d+[a-z]+\d{4})and(\d+[a-z]+\d{4})in([a-z,]+)", page)
        days = int(require(r"intimatedwithin(\d+)daysoftheloss", page)[1])
        if (details["loss_city"] not in re.split(",|and", dates[3])
                or not scan_date(dates[1]) <= loss <= scan_date(dates[2])
                or (reported - loss).days > days):
            raise rules.Unavailable("Late notification")
        notes.append(f"Notification falls within the {days}-day flood relief period.")
    if "ZD" in addons:
        zd, note = nil_depreciation(root, claim, details["intimation_date"], addon)
        notes.append(note)
        sources.append(f"{rules.ADDON}, clauses N1–N5")
    result = calc.payable(claim, items, rules.load_rates(root, version), zd_available=zd, engine_protected=engine)
    clauses += ["C7"] if result["total_loss"] else ["C3", "C4", "C8", "Schedule A"]
    if result["consumables"]:
        clauses.extend(["B8", "C4A"])
        sources.append(f"{rules.ADDON}, clauses K1–K2")
    name = rules.check_wording(root, version, clauses)
    sources.append(f"{name}, {', '.join(clauses)}")
    if authority:
        return approval(root, result, details, flood, sources)
    answer = payable._explain(claim, result, version, start)
    return reply(" ".join([answer] + notes), result["amount"], sources)


def route(question, caller, data_dir):
    if payable.ACT.search(question):
        return None
    claims = {c.upper() for c in payable.CLAIM.findall(question)}
    primary = re.split(r"[.?!]", question, maxsplit=1)[0]
    authority = re.search(r"\b(?:who|authority)\b.*(?:approv|authori[sz]|sign off)|\bapprover\b",
                          primary, re.I)
    try:
        if claims and (authority or payable.INTENT.search(question)):
            if len(claims) != 1:
                return reply("Which single claim do you mean?")
            return claim_answer(data_dir, caller, claims.pop(), authority)
        garage = re.search(r"\bG-\d{3}\b", question, re.I)
        if garage and re.search(r"labou?r|painting|denting", question, re.I):
            return labour(data_dir, garage[0].upper(), question)
        if not claims and re.search("consumables?", question, re.I) and payable.INTENT.search(question):
            return consumables(data_dir, question)
    except (rules.Unavailable, calc.Unsupported, calc.MissingRate, sqlite3.Error, OSError, BadZipFile,
            ElementTree.ParseError, ImportError, ValueError, TypeError, KeyError, ArithmeticError, StopIteration):
        return reply("I couldn't verify the records or governing rules for this calculation.", "not_found")
    return None
