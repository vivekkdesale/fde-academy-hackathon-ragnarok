"""Rates and deductibles from the rate workbook, and a check that the governing wording is readable."""
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader

ADDON = "03_Addon_Covers_Wording.pdf"
RATE_FILE = "06_Rate_Tables.xlsx"
WORDING = {"v3": "02_Policy_Wording_Private_Car_v3.pdf", "v4": "01_Policy_Wording_Private_Car_v4.pdf"}


class Unavailable(Exception):
    """A deciding file is missing or unreadable, so nothing may be computed."""


def _rate(cell):
    """'40%', 0.4, 40 and 'Nil' all become a fraction."""
    text = str(cell).strip()
    if text.lower() == "nil":
        return Decimal(0)
    percent = text.endswith("%")
    number = Decimal(text.rstrip("% "))
    value = number / 100 if percent or number > 1 else number
    if not 0 <= value <= 1:
        raise ValueError(f"rate out of range: {text}")
    return value


def _number(text):
    return int(re.search(r"\d[\d,]*", str(text)).group().replace(",", ""))


def _table(book, sheet, first_header):
    """(header, rows) of the table whose first header cell starts with first_header."""
    rows = [r for r in book[sheet].iter_rows(values_only=True) if r and r[0] is not None]
    start = next(i for i, r in enumerate(rows) if str(r[0]).strip().lower().startswith(first_header))
    return [str(h or "").strip().lower() for h in rows[start]], rows[start + 1:]


def _column(header, prefix):
    return next(i for i, h in enumerate(header) if h.startswith(prefix))


def load_rates(data_dir, version):
    """Rates for wording 'v3' or 'v4'."""
    try:
        book = load_workbook(Path(data_dir) / "documents" / RATE_FILE, data_only=True)
        header, rows = _table(book, "Depreciation", "part group")
        col = _column(header, f"wording {version}")
        groups = {"plastic": ("plastic",), "rubber": ("rubber",), "nylon": ("nylon",), "tyre": ("tyre",),
                  "tube": ("tube",), "battery": ("batter",), "fibreglass": ("fibreglass",), "glass": ("glass",)}
        depreciation = {}
        for material, words in groups.items():
            for row in rows:  # match from a word start, so "glass" does not pick up "fibreglass"
                if any(re.search(rf"\b{w}", str(row[0]).lower()) for w in words):
                    depreciation[material] = _rate(row[col])
                    break

        header, rows = _table(book, "Metal_by_age", "vehicle age")
        upto, rate = _column(header, "up to"), _column(header, "metal")
        metal = [(None if "no limit" in str(r[upto]).lower() else int(r[upto]), _rate(r[rate])) for r in rows]

        header, rows = _table(book, "Compulsory_deductible", "engine capacity")
        col = _column(header, f"wording {version}")
        deductible = [(None if str(r[0]).strip().lower().startswith("above") else _number(r[0]), _number(r[col]))
                      for r in rows]
        metal.sort(key=lambda b: (b[0] is None, b[0] or 0))
        deductible.sort(key=lambda b: (b[0] is None, b[0] or 0))
        if not (depreciation and metal and deductible):
            raise ValueError("empty rate table")
    except Exception as e:
        raise Unavailable(f"the rate tables ({RATE_FILE}) could not be read") from e
    schedules = {
        "depreciation": {material: "Schedule A" for material in depreciation},
        "metal": {limit: "Schedule A" for limit, _ in metal},
        "deductible": {limit: "Schedule B" for limit, _ in deductible},
    }
    return {"depreciation": depreciation, "metal": metal, "deductible": deductible,
            "schedules": schedules}


def _document_text(data_dir, name):
    try:
        return "\n".join(p.extract_text() or "" for p in PdfReader(Path(data_dir) / "documents" / name).pages)
    except Exception as e:
        raise Unavailable(f"the deciding wording {name} could not be read") from e


def _require_clause(text, name, label, pattern):
    # PDF extraction can join the label to the first word or split a word across lines.
    compact = re.sub(r"[\s\u00ad]+", "", unicodedata.normalize("NFKC", text))
    if not re.search(re.escape(label) + pattern, compact, re.I):
        raise Unavailable(f"the consumables rule in {name}, clause {label} could not be verified")


def check_wording(data_dir, version, labels):
    """Verify the governing clauses and the add-on terms only when relied upon."""
    name = WORDING[version]
    text = _document_text(data_dir, name)
    if "C4A" in labels:
        _require_clause(text, name, "C4A",
                        r"UndertheConsumablesadd.?on,LaneSurepaysforconsumablesusedinanadmissiblerepairinfull\.")
        addon = _document_text(data_dir, ADDON)
        _require_clause(addon, ADDON, "K1",
                        r"LaneSurepaysforconsumables,[^.]*clauseB8[^.]*usedinanadmissibleown.?damagerepair\.")
        _require_clause(addon, ADDON, "K2",
                        r"AnylimitontheamountpayableforconsumablesissetoutinclauseC4Aofthewordingthatgovernsthepolicy\.")
        labels = [label for label in labels if label != "C4A"]
    missing = [label for label in labels if not re.search(rf"(?<!\w){re.escape(label)}(?!\w)", text)]
    if missing:
        raise Unavailable(f"the deciding wording {name} could not be read in full ({', '.join(missing)} not found)")
    return name
