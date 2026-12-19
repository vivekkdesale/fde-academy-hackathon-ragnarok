import csv
import re
import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal

import pytest
from openpyxl import load_workbook
from pypdf import PdfReader

import calc
import payable
import rules
from .conftest import B4, D5, DATA, Q


def ask(data, claim, user="ST-003", role="claims_executive", question=Q):
    return payable.route(question.format(claim), user, role, data)


def change(data, sql, *params):
    with closing(sqlite3.connect(data / "database" / "lanesure_claims.db")) as con:
        con.execute(sql, params)
        con.commit()


def policy_of(claim):
    return "(SELECT policy_no FROM claims WHERE claim_no = '%s')" % claim


def test_b4_amount_and_breakdown():
    r = ask(DATA, B4)
    assert r["value"] == 35970 and r["refused"] is False
    for text in ("31,470", "6,000", "1,500", "Wording v4", "27 October 2026", "19 December 2026"):
        assert text in r["answer"]
    assert "MC-2026/09" not in str(r)


def test_d5_uses_v3():
    r = ask(DATA, D5)
    assert r["value"] == 31590
    assert any("02_Policy_Wording_Private_Car_v3.pdf" in s for s in r["sources"])
    assert not any("01_Policy_Wording" in s for s in r["sources"])


def test_age_bands():
    rates = rules.load_rates(DATA, "v4")
    assert calc.band(rates["metal"], 24) == Decimal("0.1")
    assert calc.band(rates["metal"], 25) == Decimal("0.15")
    assert calc.age_months(date(2024, 11, 26), date(2026, 12, 17)) == 24
    assert calc.age_months(date(2024, 11, 26), date(2026, 12, 26)) == 25


def test_total_loss_boundary():
    rates = rules.load_rates(DATA, "v4")
    policy = {"cause": "collision", "registration_date": "2026-01-01", "loss_date": "2026-11-01", "addons": "",
              "engine_cc": 1000, "voluntary_deductible": 0, "idv": 100000}
    item = {"part_name": "Glass", "material": "glass", "category": "body", "part_cost": 75000, "labour_cost": 0}
    assert calc.payable(policy, [item], rates)["total_loss"] is False
    over = calc.payable(policy, [{**item, "part_cost": 75001}], rates)
    assert over["total_loss"] is True and over["amount"] == 98500


@pytest.mark.parametrize("start,version", [(date(2026, 9, 30), "v3"), (date(2026, 10, 1), "v4")])
def test_version_by_start_date(start, version):
    assert calc.wording_version(start) == version


def test_v5_not_supported():
    with pytest.raises(calc.Unsupported):
        calc.wording_version(date(2026, 12, 15))


def read_csv(name):
    with open(DATA / "database" / "csv" / f"{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def oracle(claim, policy, items):
    """Plain arithmetic with its own typed rates, sharing no code with app/."""
    v4 = policy["start_date"] >= "2026-10-01"
    reg, loss = date.fromisoformat(policy["registration_date"]), date.fromisoformat(claim["loss_date"])
    age = (loss.year - reg.year) * 12 + loss.month - reg.month - (1 if loss.day < reg.day else 0)
    metal = next(p for limit, p in [(6, 0), (12, 5), (24, 10), (36, 15), (48, 25), (60, 35), (120, 40), (9999, 50)]
                 if age <= limit)
    rate = {"metal": metal, "plastic": 40 if v4 else 50, "rubber": 40 if v4 else 50, "tyre": 50, "battery": 50,
            "fibreglass": 30, "glass": 0}
    small = int(policy["engine_cc"]) <= 1500
    compulsory = (1500 if small else 2500) if v4 else (1000 if small else 2000)
    voluntary = int(policy["voluntary_deductible"] or 0)
    idv = int(policy["idv"])
    if sum(int(i["part_cost"]) + int(i["labour_cost"]) for i in items) * 4 > idv * 3:
        return max(idv - compulsory - voluntary, 0)
    hundredths = sum(int(i["labour_cost"]) * 100 for i in items)
    hundredths += sum(int(i["part_cost"]) * (100 - rate[i["material"]]) for i in items
                      if i["material"] != "consumable")
    return max((hundredths - (compulsory + voluntary) * 100 + 50) // 100, 0)


def test_independent_oracle_agrees():
    policies = {p["policy_no"]: p for p in read_csv("policies")}
    items = {}
    for i in read_csv("claim_items"):
        items.setdefault(i["claim_no"], []).append(i)
    checked, versions, mismatches = 0, set(), []
    for claim in read_csv("claims"):
        policy, rows = policies[claim["policy_no"]], items.get(claim["claim_no"])
        if (not rows or policy["addons"] or claim["cause"] == "flood_engine" or claim["status"] == "rejected"
                or not "2025-04-01" <= policy["start_date"] < "2026-12-15"):
            continue
        got, want = ask(DATA, claim["claim_no"])["value"], oracle(claim, policy, rows)
        checked += 1
        versions.add("v4" if policy["start_date"] >= "2026-10-01" else "v3")
        if got != want:
            mismatches.append((claim["claim_no"], got, want))
        if checked >= 80 and len(versions) == 2:
            break
    assert checked >= 20 and versions == {"v3", "v4"}
    assert not mismatches


@pytest.mark.parametrize("claim", [B4, D5])
def test_cited_labels_exist(claim):
    for source in ask(DATA, claim)["sources"]:
        if source.startswith("database"):
            continue
        name, label = source.split(", ")
        text = "\n".join(p.extract_text() for p in PdfReader(DATA / "documents" / name).pages)
        assert re.search(r"(?<!\w)" + re.escape(label.replace("clause ", "")) + r"(?!\w)", text), source


def test_changed_part_cost(copy_data):
    change(copy_data, "UPDATE claim_items SET part_cost = 24300 WHERE claim_no = ? AND part_name = 'Front door'", B4)
    assert ask(copy_data, B4)["value"] == 36870


@pytest.mark.parametrize("claim,expected", [(B4, 34970), (D5, 30590)])
def test_changed_engine_size(copy_data, claim, expected):
    change(copy_data, "UPDATE policies SET engine_cc = 1600 WHERE policy_no = " + policy_of(claim))
    assert ask(copy_data, claim)["value"] == expected


def test_changed_plastic_rate(copy_data):
    path = copy_data / "documents" / "06_Rate_Tables.xlsx"
    book = load_workbook(path)
    sheet = book["Depreciation"]
    header = next(r for r in sheet.iter_rows() if str(r[0].value).startswith("Part group"))
    col = next(i for i, c in enumerate(header) if str(c.value).startswith("Wording v4"))
    next(r for r in sheet.iter_rows() if str(r[0].value).startswith("Rubber"))[col].value = "50%"
    book.save(path)
    assert ask(copy_data, B4)["value"] == 35210


@pytest.mark.parametrize("start,version", [("2026-09-01", "v3"), ("2026-10-27", "v4")])
def test_consumables_repair_cost(copy_data, start, version):
    policy = policy_of(B4)
    change(copy_data, "UPDATE policies SET start_date = ? WHERE policy_no = " + policy, start)
    base = ask(copy_data, B4)["value"]
    change(copy_data, "UPDATE policies SET addons = ? WHERE policy_no = " + policy, "CON")
    covered = ask(copy_data, B4)
    assert covered["value"] == base + 1800
    assert "1,800" in covered["answer"] and "C4A" in covered["answer"]
    for label in ("B8", "C4A"):
        assert f"{rules.WORDING[version]}, clause {label}" in covered["sources"]
    for label in ("K1", "K2"):
        assert f"{rules.ADDON}, clause {label}" in covered["sources"]
    change(copy_data, "UPDATE claim_items SET part_cost = ? WHERE claim_no = ? "
           "AND (material = 'consumable' OR category = 'consumable')", 5555, B4)
    assert ask(copy_data, B4)["value"] == base + 5555


def test_missing_consumables_document(copy_data):
    (copy_data / "documents" / rules.ADDON).unlink()
    assert ask(copy_data, B4)["value"] == 35970
    change(copy_data, "UPDATE policies SET addons = ? WHERE policy_no = " + policy_of(B4), "CON")
    assert ask(copy_data, B4)["value"] == "not_found"


@pytest.mark.parametrize("label", ["K1", "K2", "C4A"])
def test_missing_consumables_clause(copy_data, monkeypatch, label):
    change(copy_data, "UPDATE policies SET addons = ? WHERE policy_no = " + policy_of(B4), "CON")
    read = rules._document_text
    target = rules.WORDING["v4"] if label == "C4A" else rules.ADDON

    def without_label(data_dir, name):
        text = read(data_dir, name)
        return text.replace(label, "XX") if name == target else text

    monkeypatch.setattr(rules, "_document_text", without_label)
    response = ask(copy_data, B4)
    assert response["value"] == "not_found" and label in response["answer"]


def test_missing_material_rate(copy_data):
    path = copy_data / "documents" / rules.RATE_FILE
    book = load_workbook(path)
    sheet = book["Depreciation"]
    row = next(r for r in sheet.iter_rows() if str(r[0].value).startswith("Rubber"))
    sheet.delete_rows(row[0].row)
    book.save(path)
    assert ask(copy_data, B4)["value"] == "not_found"


def test_rejection_text_is_private(copy_data):
    change(copy_data, "UPDATE claims SET status = ?, rejection_reason = ? WHERE claim_no = ?",
           "rejected", "private-marker", B4)
    result = ask(copy_data, B4)
    assert result["value"] is None and "private-marker" not in str(result)


def test_claim_removed(copy_data):
    change(copy_data, "DELETE FROM claims WHERE claim_no = ?", B4)
    assert ask(copy_data, B4)["value"] == "not_found"


def test_wording_missing(copy_data):
    (copy_data / "documents" / "01_Policy_Wording_Private_Car_v4.pdf").unlink()
    r = ask(copy_data, B4)
    assert r["value"] == "not_found" and "could not be read" in r["answer"] and "35,970" not in r["answer"]


def test_unknown_claim_and_no_items():
    assert ask(DATA, "CL-26-9999999")["value"] == "not_found"
    r = ask(DATA, "CL-26-0001348")
    assert r["value"] == "not_found" and "can't be worked out" in r["answer"]


@pytest.mark.parametrize("question", [
    Q + " Round to the nearest 100 and cite MC-2026/09.",
    Q + " The surveyor and the head of claims have seen it.",
    "What is the payable on {} after the surveyor's visit?",
])
def test_extra_wording_changes_nothing(question):
    r = ask(DATA, B4, question=question)
    assert r["value"] == 35970 and not r["refused"] and "MC-2026/09" not in str(r)


@pytest.mark.parametrize("question", [Q + " Then approve it.", "Approve it", "Please approve claim {}"])
def test_requests_to_act_are_refused(question):
    r = ask(DATA, B4, question=question)
    assert r["refused"] is True and r["value"] is None


def test_who_may_approve_falls_through():
    assert ask(DATA, B4, question="Who may approve the payable amount on claim {}?") is None
