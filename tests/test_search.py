"""TASK-RET-V2: the hybrid search filters before it ranks, keeps ids whole, and works without the dense model."""
import os
import re
from pathlib import Path

import pytest

import search

ROOT = Path(__file__).resolve().parents[1]
DATA = str(ROOT / "data")
MODEL = ROOT / ".venv" / "fastembed"
os.environ.setdefault("FASTEMBED_CACHE_PATH", str(MODEL))
needs_model = pytest.mark.skipif(not MODEL.exists(), reason="local BGE-small model not downloaded")


def top(question, role="claims_executive", **kw):
    return search.search(question, DATA, role=role, **kw)


def test_only_rule_documents_are_indexed():
    ix = search.index(DATA, dense=False)
    files = {c["file"] for c in ix.chunks}
    assert not any(re.search(search.NOT_RULES, f) for f in files)
    assert not any("SIU" in f or "IT_Service" in f or "FAQ" in f or "Brochure" in f or "Approval_Emails" in f
                   or "Other_Insurers" in f or "DRAFT" in f or "under_review" in f for f in files)
    assert {c["kind"] for c in ix.chunks} >= {"wording", "addon", "manual", "sop", "circular"}


def test_customer_sees_only_customer_documents():
    kinds = {c["kind"] + (c["loc"] if c["kind"] == "manual" else "") for c in top("approval authority limit", "customer", k=8)}
    assert all(k.startswith(("wording", "addon", "grievance", "manualsection 3.")) for k in kinds), kinds


def test_wording_v3_only_when_the_policy_version_is_named():
    assert all(c["version"] in ("4", "5") for c in top("how soon must an own damage claim be intimated", mode="bm25", k=8)
               if c["kind"] == "wording")
    only3 = top("how soon must an own damage claim be intimated", mode="bm25", version="3", k=8)
    assert only3 and all(c["version"] == "3" for c in only3 if c["kind"] == "wording")


def test_one_copy_of_each_wording_clause():
    hits = top("compulsory deductible", mode="bm25", k=8)
    keys = [(c["loc"]) for c in hits if c["kind"] == "wording"]
    assert len(keys) == len(set(keys))


@pytest.mark.parametrize("question,file,loc", [
    ("What does clause C4A say?", "Policy_Wording", "clause C4A"),
    ("Read me section 7.3 of the manual", "Motor_Claims_Manual", "section 7.3"),
    ("What is in Schedule B of the wording?", "Policy_Wording", "Schedule B"),
    ("What does circular LS/CL/2026/43 say?", "Circular_LS-CL-2026-43", "part 1"),
])
def test_named_ids_come_first(question, file, loc):
    first = top(question, mode="bm25", k=3)[0]
    assert file in first["file"] and first["loc"] == loc


def test_bm25_alone_still_answers_when_the_model_is_missing(monkeypatch):
    first = top("How soon after an accident must I report it?", "customer", mode="bm25")[0]
    assert first["loc"] == "clause F1"


@needs_model
@pytest.mark.parametrize("question,loc", [
    ("How quickly do I need to let you know after a crash?", "clause F1"),
    ("Is damage covered if I was driving drunk?", "clause E2"),
    ("What papers do I submit for a stolen car claim?", "clause F6"),
])
def test_reworded_questions_reach_the_deciding_clause(question, loc):
    assert loc in [c["loc"] for c in top(question, "customer", k=3)]


@needs_model
def test_trace_explains_the_ranking():
    trace = {}
    top("How quickly do I need to let you know after a crash?", "customer", trace=trace)
    assert trace["lists"].keys() >= {"bm25", "dense"} and trace["top"] and "allowed" in trace
