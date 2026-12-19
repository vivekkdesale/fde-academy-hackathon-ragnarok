"""Resolve dated cashless status and collision photo-assessment limits."""
import re
from datetime import date
from pathlib import Path
from functools import lru_cache

from openpyxl import load_workbook

from retrieval import (DAY, SOP, STAFF, TODAY, amount, clauses, day, denied, document,
                       missing, reply, wording)


def as_of(q):
    match = re.search(DAY + r"|\d{4}-\d\d-\d\d", q)
    if match:
        raw = match[0]
        return date.fromisoformat(raw) if "-" in raw else day(raw)
    if re.search(r"\b(?:19|20)\d\d\b|yesterday|tomorrow|last (month|week)", q):
        raise ValueError("Unknown date")
    return TODAY


def garage(root, code, when):
    changes = {}
    folder = root / "11_Weekly_Bulletins"
    for path in sorted(folder.glob("bulletin_*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            event = re.match(r"- From (" + DAY + "), garage " + code +
                             r" .*? (is suspended|is back|has joined) ", line)
            correction = re.search(r"Correction .*?: garage " + code +
                                   r" .*? returned .*? from (" + DAY + "), not (" + DAY + ")", line)
            if event:
                changes[day(event[1])] = (event[2] != "is suspended", path.name)
            if correction:
                changes.pop(day(correction[2]), None)
                changes[day(correction[1])] = (True, path.name)
    prior = [dt for dt in changes if dt <= when]
    if prior:
        active, source = changes[max(prior)]
    else:
        path = next(root.glob("07_Network_Garages_as_of_????-??-??.xlsx"))
        if when < date.fromisoformat(path.stem[-10:]) or not folder.is_dir():
            return missing()
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            sheet = book.active
            status = next(row[3] for row in sheet.values if row[0] == code)
            active = {"Yes": True, "No": False}[status]
            source = path.name + ", sheet " + sheet.title
        finally:
            book.close()
    value = "yes" if active else "no"
    return reply(value, f"Cashless service at {code} on {when}: {value}.", source + ", " + code)


@lru_cache(maxsize=32)
def circular_text(path, modified):
    if path.stem.endswith("_scanned"):
        try:
            from evidence import page_text
            return page_text(path) or ""
        except Exception:
            # Never substitute a scan's embedded layer for its image.
            return ""
    return document(path)


def photo(root, when):
    rules = {}
    withdrawn = {}
    reversions = []
    for path in sorted((root / "10_Circulars").glob("Circular_LS-CL-*.pdf")):
        text = " ".join(circular_text(path, path.stat().st_mtime_ns).split())
        if "photo" not in text.lower():
            continue
        withdrawal = re.search(r"Circular LS/CL/(\d{4}/\d+) .*?is withdrawn with effect from ("
                               + DAY + ")", text)
        if withdrawal:
            withdrawn[withdrawal[1]] = day(withdrawal[2])
            if "within the limit in SOP section 4" in text and day(withdrawal[2]) <= when:
                reversions.append((day(withdrawal[2]), path.name))
        rule = re.search(r"With effect from (" + DAY + r"), a collision claim may be assessed "
                         r"on photographs when the garage estimate is up to ₹([\d,]+)", text, re.I)
        if rule and "replaces the limit in SOP section 4" in text:
            code = re.search(r"Circular LS/CL/(\d{4}/\d+)", text)[1]
            rules[code] = (day(rule[1]), path.name, amount(rule[2]))
    active = [item for code, item in rules.items()
              if item[0] <= when < withdrawn.get(code, date.max)]
    if not active:
        # Only interpolate between known changes, never extrapolate if the
        # current replacement circular is missing.
        if not reversions or not any(dt > when for dt, _, _ in rules.values()):
            return missing()
        _, source = max(reversions)
        sop = " ".join(document(root / SOP).split())
        value = amount(re.search(r"4\. Survey Assign a physical survey when the garage "
                                 r"estimate exceeds ₹([\d,]+)", sop)[1])
        return reply(value, f"The SOP photo-assessment limit is ₹{value:,}.",
                     source + ", paragraphs 1 and 2", SOP + ", section 4")
    _, source, value = max(active)
    name, text = wording(root, when)
    base = amount(re.search(r"above ₹([\d,]+)", clauses(text)["F3"])[1])
    return reply(value, f"The collision photo-assessment limit is ₹{value:,} under the "
                 f"circular replacing the SOP limit. Wording F3 states ₹{base:,}.",
                 source + ", paragraph 1", name + ", F3")


def route(question, caller, data_dir):
    q = question.lower()
    codes = set(re.findall(r"\bg-\d+\b", q))
    network = codes and re.search("cashless|network|suspend|reinstate", q)
    survey = re.search("photo|physical survey", q) and "collision" in q and "flood" not in q
    if not (network or survey):
        return None
    if caller.get("role") not in STAFF:
        return denied()
    try:
        root = Path(data_dir) / "documents"
        when = as_of(q)
        if when > TODAY:
            return missing()
        if network:
            if len(codes) != 1:
                return reply(None, "Which garage ID should I check?")
            return garage(root, codes.pop().upper(), when)
        return photo(root, when)
    except Exception:
        # Broken workbooks, PDFs and invalid dates cannot establish an answer.
        return missing()
