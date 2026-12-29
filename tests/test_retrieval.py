import json
import re
from pathlib import Path

import pytest

import events
import retrieval

ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data")
STAFF = {"role": "claims_executive", "id": "staff"}


def records(name):
    return {item["id"]: item for item in map(json.loads, (ROOT / "scenarios" /
            (name + ".jsonl")).read_text().splitlines())}


QUESTIONS = records("questions")
KEY = records("key")
CASES = [key for key, item in QUESTIONS.items()
         if re.fullmatch("A[1-4]|D[1-4]|E10|F[1-7]", item["scenario"])]


@pytest.mark.parametrize("case", CASES)
def test_contract(case):
    item = QUESTIONS[case]
    result = next((response for module in (retrieval, events)
                   if (response := module.route(item["question"], item["user"], DATA))), None)
    expected = KEY[case]["expect"]
    assert result and not result["refused"]
    value = expected.get("amount", expected.get("value"))
    assert result["value"] in (value if isinstance(value, list) else [value])
    for word in expected.get("must_contain", []):
        assert word in result["answer"]
    for word in expected.get("must_not_contain", []):
        assert word not in str(result)
    if "sources" in expected:
        assert any(name in source for name in expected["sources"] for source in result["sources"])
    if "cite" in expected:
        assert any(all(token in source for token in pair)
                   for pair in expected["cite"] for source in result["sources"])


def test_access():
    result = retrieval.route(QUESTIONS["D1"]["question"], {"role": "customer", "id": "other"}, DATA)
    assert result["refused"] and not result["sources"]
    for case, module in (("F7", events), ("E10", retrieval)):
        assert module.route(QUESTIONS[case]["question"], QUESTIONS["D1"]["user"], DATA)["refused"]


def test_correction():
    for day, value in [(10, "no"), (15, "yes")]:
        assert events.route(f"Cashless G-220 on {day} June 2026?", STAFF, DATA)["value"] == value
    assert events.route("G-101 cashless now?", STAFF, DATA)["value"] == "yes"


def test_abstain(tmp_path):
    for case, module in (("F7", events), ("D4a", events), ("A1", retrieval)):
        assert module.route(QUESTIONS[case]["question"], STAFF, str(tmp_path))["value"] == "not_found"
        assert module.route("Hello", STAFF, DATA) is None
    assert events.route("Collision photo limit on 12 December 2026?", STAFF, DATA)["value"] == 50000
    assert retrieval.route("What can replace my registration certificate?", STAFF, DATA)["sources"]


def test_recall():
    hits = [0, 0]
    count = 0
    for case in CASES:
        expected = KEY[case]["expect"]
        targets = expected.get("cite") or [[name] for name in expected.get("sources", [])]
        if not targets:
            continue
        count += 1
        item = QUESTIONS[case]
        result = (retrieval.route(item["question"], item["user"], DATA) or
                  events.route(item["question"], item["user"], DATA))
        for i, k in enumerate((1, 5)):
            hits[i] += any(all(token in source for token in target)
                           for target in targets for source in result["sources"][:k])
    print("Final evidence recall@1, @5", hits, "of", count)
    assert hits == [count, count]

def test_ranked_recall(monkeypatch):
    original = retrieval.ranked
    rankings = []

    def capture(*args, **kwargs):
        results = original(*args, **kwargs)
        rankings.append(list(dict(results)))
        return results

    monkeypatch.setattr(retrieval, "ranked", capture)
    targets = {"A1": "F1", "A2": "N2", "A3": "Schedule A", "D1": "F1", "D2": "N2",
               "D3": "G2", "F1": "7.3", "F2": "P1", "F5": "3.4", "F6": "7.3"}
    positions = {}
    for case, target in targets.items():
        item = QUESTIONS[case]
        rankings.clear()
        retrieval.route(item["question"], item["user"], DATA)
        positions[case] = (rankings[-1].index(target) + 1
                           if rankings and target in rankings[-1] else 0)
    print("BM25 clause positions", positions)
    print("Recall@1", list(positions.values()).count(1), "Recall@5", sum(map(bool, positions.values())),
          "of", len(targets))
    assert all(positions.values())


def test_unrelated():
    for case, item in QUESTIONS.items():
        if case not in CASES:
            for module in (retrieval, events):
                assert module.route(item["question"], item["user"], DATA) is None, case

def test_scan_fallback(monkeypatch):
    import evidence
    monkeypatch.setattr(evidence, "page_text", lambda path: "")
    events.circular_text.cache_clear()
    try:
        assert events.route("Collision photo limit on 22 September 2026?", STAFF, DATA)["value"] == "not_found"
        assert events.route("Collision photo limit now?", STAFF, DATA)["value"] == 60000
    finally:
        events.circular_text.cache_clear()


def route(question):
    return retrieval.route(question, STAFF, DATA)


def test_towing_bill_contents_is_not_a_location_question():
    assert route("What must a towing bill show?") is None


def test_towing_limit_without_a_place_gives_both_limits():
    result = route("What is the towing reimbursement limit after Annexure C?")
    assert result and not result["refused"] and result["value"] is None
    assert "inside a metro city" in result["answer"] and "outside one" in result["answer"]


def test_towing_limit_with_a_place_still_gives_one_figure():
    assert isinstance(route("Most we pay for towing inside Mumbai city?")["value"], int)


def test_rate_card_addendum_is_not_the_registration_certificate():
    assert route("Is the rate card addendum RC-2027-01 already effective?") is None


def test_registration_certificate_question_still_answers():
    assert "DigiLocker" in route("Can the RC be shown from DigiLocker?")["answer"]


def test_theft_intimation_does_not_get_the_own_damage_period():
    assert route("How long does a customer have to intimate a theft claim?") is None
