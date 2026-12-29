"""Is there relief from the intimation limit for a flood in a city and a period? Read from the relief circulars.

A relief circular names its cities and dates (manual 16.1). Anything it does not name keeps the limit in clause F1.
Staff only. No claim decisions: a question that names a claim goes to the other handlers.
"""
import re
from datetime import date, datetime
from pathlib import Path

import retrieval

DAY = retrieval.DAY
EVENT = re.compile(r"\b(?:flood\w*|rain\w*|monsoon|water[ -]?logg\w*)\b")
ASKED = re.compile(r"\b(?:relief|late|intimat\w*|report\w*|register\w*|accept\w*|deadline|extension|extended)\b")
MONTH = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|December) (\d{4})\b")
PLACE = re.compile(r"\b(?:in|at|across|for|from)\s+([A-Z][a-z]+(?:-\d)?)")


def _circulars(root):
    folder = root / "10_Circulars"
    for path in sorted(folder.glob("*.pdf")):
        if "scanned" in path.name:
            continue
        try:
            text = " ".join(retrieval.document(path).split())
        except ValueError:
            continue
        number = re.search(r"Circular LS/CL/(\d{4})/(\d+)", text)
        if number:
            yield path.name, f"LS/CL/{number[1]}/{number[2]}", text


def _relief(text):
    """(start, end, cities, days, lapse) of a relief circular, or None."""
    if not re.search(r"Subject: Relief", text):
        return None
    span = re.search(r"between (" + DAY + ") and (" + DAY + r") in ([^.]+)\.", text)
    days = re.search(r"within (\d+) days of the loss", text)
    if not (span and days):
        return None
    lapse = re.search(r"lapses on (" + DAY + ")", text)
    cities = {c.strip().lower() for c in re.split(r",| and ", span[3]) if c.strip()}
    return (retrieval.day(span[1]), retrieval.day(span[2]), cities, int(days[1]),
            retrieval.day(lapse[1]) if lapse else None)


def _when(question):
    """The loss period the question names, as (first day, last day, words), or None."""
    one = re.search(r"\b(" + DAY + r")\b", question)
    if one:
        try:
            d = retrieval.day(one[1])
            return d, d, one[1]
        except ValueError:
            return None
    m = MONTH.search(question)
    if m:
        first = datetime.strptime(f"1 {m[1]} {m[2]}", "%d %B %Y").date()
        nxt = date(first.year + (first.month == 12), first.month % 12 + 1, 1)
        return first, date.fromordinal(nxt.toordinal() - 1), f"{m[1]} {m[2]}"
    return None


def route(question, caller, data_dir):
    q = question.lower()
    if caller.get("role") not in retrieval.STAFF or not EVENT.search(q) or not ASKED.search(q):
        return None
    if re.search(r"\b(?:cl-\d|ls-pc-)", q) or "relief" not in q and not re.search(r"\b(?:late|extension|extended|deadline)\b", q):
        return None
    place = PLACE.search(question)
    if not place:
        return None
    city = place[1].lower()
    root = Path(data_dir) / "documents"
    try:
        docs = list(_circulars(root))
        text = retrieval.document(root / retrieval.MANUAL)
        if "16.1" not in retrieval.clauses(text):
            return None
        _, wording = retrieval.wording(root)
        period = re.search(r"within (\d+ (?:hours|days)) of the loss", retrieval.clauses(wording)["F1"])[1]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    when = _when(question)
    named, sources = [], []
    for name, number, body in docs:
        rule = _relief(body)
        if rule and city in rule[2]:
            named.append((name, number, rule))
    hit = [n for n in named if when and when[0] <= n[2][1] and when[1] >= n[2][0]]
    if hit:
        name, number, (start, end, _, days, lapse) = hit[0]
        return retrieval.reply(None, f"Yes. Circular {number} gives relief for flood losses in {place[1]} between "
                               f"{start:%-d %B %Y} and {end:%-d %B %Y}: a claim intimated within {days} days of the loss "
                               f"is on time. Outside those dates clause F1 ({period}) applies.",
                               f"10_Circulars/{name}", retrieval.MANUAL + ", section 16.1")
    notes = []
    for name, number, body in docs:
        if _relief(body):
            continue
        if re.search(r"\b" + re.escape(city) + r"\b", body, re.I) and re.search(r"rainfall|flood", body, re.I):
            notes.append(f"Circular {number} reports heavy rain in {place[1]} but gives no relief dates "
                         "(a relief circular, if any, will follow).")
            sources.append(f"10_Circulars/{name}")
    if named and not when:
        lines = [f"circular {n[1]} for {n[2][0]:%-d %B %Y} to {n[2][1]:%-d %B %Y}" for n in named]
        return retrieval.reply(None, f"Relief for {place[1]} comes only from a relief circular that names the city "
                               f"and the dates: {'; '.join(lines)}. Other losses keep the limit in clause F1 ({period}).",
                               *[f"10_Circulars/{n[0]}" for n in named], retrieval.MANUAL + ", section 16.1")
    where = f" for {when[2]}" if when else ""
    older = " Earlier seasons' relief circulars have lapsed (manual 16.4)." if named else ""
    return retrieval.reply(None, f"No relief circular covers {place[1]}{where}. Relief applies only where a relief "
                           f"circular names the city and the dates, so clause F1 applies unchanged: {period} "
                           f"(manual 16.1). " + " ".join(notes) + older,
                           retrieval.MANUAL + ", section 16.1", *dict.fromkeys(sources))
