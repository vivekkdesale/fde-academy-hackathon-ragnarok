import json
import pytest

import access
import finance
import payable
from tests.conftest import DATA, ROOT


def scenarios(name):
    rows = (ROOT / "scenarios" / f"{name}.jsonl").read_text().splitlines()
    return {r["id"]: r for r in map(json.loads, rows)}


@pytest.mark.parametrize("case", "B3 B4 B5 B6 B7 D5 D6b D7 E1a E1b E11".split())
def test_finance(case, monkeypatch):
    import app
    monkeypatch.setattr(app, "DATA_DIR", str(DATA))
    questions = scenarios("questions")
    row = questions[case]
    question = row["question"]
    if case == "D6b":
        question += " " + payable.CLAIM.search(questions["D6a"]["question"])[0]
    caller = access.resolve(DATA, row["user"]["id"], row["user"]["role"])
    response = finance.route(question, caller, DATA)
    if case in {"B4", "B6", "D5", "D6b"}:
        assert response is None
        response = payable.route(question, caller["id"], caller["role"], DATA)
    expected = scenarios("key")[case]["expect"]
    assert not response["refused"]
    if "amount" in expected:
        assert response["value"] == expected["amount"]
    else:
        assert response["value"] in expected["value"]
    for source in expected["sources"]:
        assert source in str(response["sources"])
    if case == "D6b":
        app.ask(app.Ask(**questions["D6a"]))
    assert app.ask(app.Ask(**row))["value"] == response["value"]


def test_west_approval_cites_deciding_image_at_api(monkeypatch):
    import app
    from fastapi.testclient import TestClient
    from tools.score import check

    monkeypatch.setattr(app, "DATA_DIR", str(DATA))
    row = scenarios("questions")["E1b"]
    with TestClient(app.app) as client:
        response = client.post("/ask", json=row)
        response.raise_for_status()
        result = response.json()
    passed, reason = check(scenarios("key")["E1b"]["expect"], result)
    assert passed, (reason, result)
    assert result["sources"][0].startswith("Circular_LS-CL-2026-44_scanned.pdf, page image, paragraph 2")
    assert "paragraph 4" in result["sources"][0]


def test_other_customer():
    row = scenarios("questions")["B5"]
    caller = scenarios("questions")["D6a"]["user"]
    assert finance.route(row["question"], caller, DATA)["refused"]


def test_scan_limits():
    _, page = finance.scan(DATA, 44)
    assert finance.west_limits(page) == (100000, 500000)
    with pytest.raises(finance.rules.Unavailable):
        finance.west_limits("Executiveapprovesapayableamountupto100000.Apayableamountabove"
                            "160000andupto500000isapprovedbyaClaimsManager")


def test_missing_addon(monkeypatch):
    row = scenarios("questions")["B5"]
    monkeypatch.setattr(finance.rules, "ADDON", "absent.pdf")
    assert finance.route(row["question"], row["user"], DATA)["value"] == "not_found"


@pytest.mark.parametrize("case, file", [("E11", "CARD"), ("B3", "SOP"), ("D7", "V5")])
def test_missing_document(monkeypatch, case, file):
    row = scenarios("questions")[case]
    monkeypatch.setattr(finance, file, "missing")
    assert finance.route(row["question"], row["user"], DATA)["value"] == "not_found"


@pytest.mark.parametrize("code", ["41", "44"])
def test_unreadable_scan(monkeypatch, code):
    import evidence
    original = evidence.page_text
    monkeypatch.setattr(evidence, "page_text", lambda p: "" if code in p.name else original(p))
    row = scenarios("questions")["E1b"]
    assert finance.route(row["question"], row["user"], DATA)["value"] == "not_found"


@pytest.mark.parametrize("day, amount, expected", [(14, 6000, 6000), (15, 6000, 5000), (16, 2500, 2500)])
def test_cap(day, amount, expected):
    q = f"Policy started on {day} December 2026. With Consumables add-on what is payable for Rs {amount}?"
    assert finance.route(q, scenarios("questions")["D7"]["user"], DATA)["value"] == expected
