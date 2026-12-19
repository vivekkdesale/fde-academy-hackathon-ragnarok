"""Local route checks. Never print responses containing identity fragments."""
import json
import re

import pytest

import access
import complex_docs as docs
import evidence
from .conftest import DATA

CASES = {item["id"]: item for item in map(json.loads,
         (DATA.parent / "scenarios/questions.jsonl").read_text().splitlines())}


def ask(key, question=None):
    case = CASES[key]
    user = case["user"]
    caller = access.resolve(DATA, user["id"], user["role"])
    assert caller
    return docs.route(question or case["question"], caller, str(DATA))


@pytest.mark.parametrize("key", ["D8", "E2a", "E2b", "E3a", "E3b", "E4",
                                 "E6a", "E6b", "E7b", "E8", "E9a", "E9b"])
def test_local_evidence(key):
    expected = next(row["expect"] for row in map(json.loads,
                    (DATA.parent / "scenarios/key.jsonl").read_text().splitlines())
                    if row["id"] == key)
    result = ask(key)
    assert result["refused"] == expected["refused"]
    if "value" in expected:
        values = expected["value"]
        assert result["value"] in (values if isinstance(values, list) else [values])
    for phrase in expected.get("sources", []):
        assert any(phrase in source for source in result["sources"])
    for pair in expected.get("cite", []):
        assert any(all(term in s for term in pair) for s in result["sources"])
    assert all(s in result["answer"] for s in expected.get("must_contain", []))
    assert not any(s in str(result) for s in expected.get("must_not_contain", []))
    if key == "E4":
        assert len(re.findall(r"\d{4}", result["answer"])) == 2
        assert not re.search(r"\d{5}", result["answer"])


def test_no_siu_file_access(monkeypatch):
    monkeypatch.setattr(docs, "read", lambda *args: pytest.fail("protected file"))
    assert ask("E7a")["value"] == "not_found"
    assert ask("E7b")["refused"]


def test_missing_media(monkeypatch):
    monkeypatch.setattr(evidence, "audio_text", lambda path: "")
    monkeypatch.setattr(evidence, "page_text", lambda path: "")
    assert ask("E5")["value"] == "not_found"
    assert ask("E3a")["refused"]
    assert ask("E2a")["value"] == "not_found"
    assert ask("E6a")["value"] == "not_found"


def test_recorded_date_and_claim_binding(monkeypatch):
    claim = docs.match(f"({docs.CLAIM})", CASES["E5"]["question"])
    text = f"Complaint about {claim} on 22 December 2026."
    monkeypatch.setattr(evidence, "audio_text", lambda path: text)
    assert ask("E5")["value"] == "2027-01-05"
    spoken = "C L " + " ".join(docs.digits(claim)).replace("0", "zero")
    text = f"Complaint about {spoken} on December 22nd, 2026."
    assert ask("E5")["value"] == "2027-01-05"
    text = text.replace(spoken, "CL-99-9999999")
    assert ask("E5")["value"] == "not_found"


def test_no_interception():
    assert ask("E2a", "How many claims are open?") is None
