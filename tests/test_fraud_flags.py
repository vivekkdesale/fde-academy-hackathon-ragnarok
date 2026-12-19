"""Fraud flags: a claims manager can ask about one claim or the list; nobody else learns anything."""
import sqlite3
from pathlib import Path

import pytest

import access
import lookups

DATA = str(Path(__file__).resolve().parents[1] / "data")


def rows(sql):
    con = sqlite3.connect(f"file:{DATA}/database/lanesure_claims.db?mode=ro", uri=True)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


MANAGER = access.resolve(DATA, "ST-031", "claims_manager")
EXECUTIVE = access.resolve(DATA, "ST-003", "claims_executive")
FLAGGED = rows("SELECT claim_no FROM claims WHERE fraud_flag=1 ORDER BY claim_no")[0][0]
CLEAN = rows("SELECT claim_no FROM claims WHERE fraud_flag=0 ORDER BY claim_no")[0][0]
OWNER = rows(f"SELECT p.customer_id FROM claims c JOIN policies p ON p.policy_no=c.policy_no "
             f"WHERE c.claim_no='{FLAGGED}'")[0][0]
CUSTOMER = access.resolve(DATA, OWNER, "customer")


def ask(question, caller=MANAGER):
    return lookups.route(question, caller, DATA)


@pytest.mark.parametrize("claim,value", [(FLAGGED, "yes"), (CLEAN, "no")])
def test_one_claim_is_answered_yes_or_no(claim, value):
    out = ask(f"Is claim {claim} flagged for fraud?")
    assert out["value"] == value and not out["refused"]


def test_open_flagged_count_and_list_match_the_database():
    expected = rows("SELECT claim_no FROM claims WHERE fraud_flag=1 AND status NOT IN ('settled','rejected')")
    out = ask("Which open claims are flagged for fraud?")
    assert out["value"] == len(expected) and all(c in out["answer"] for (c,) in expected)


def test_all_flagged_claims():
    assert ask("How many claims are flagged for fraud?")["value"] == len(rows("SELECT 1 FROM claims WHERE fraud_flag=1"))


@pytest.mark.parametrize("caller", [EXECUTIVE, CUSTOMER])
@pytest.mark.parametrize("question", [
    "Which claims are flagged for fraud?", "How many claims are flagged?", f"Is claim {FLAGGED} flagged for fraud?",
])
def test_others_are_refused_and_learn_nothing(caller, question):
    out = ask(question, caller)
    assert out["refused"] and FLAGGED not in out["answer"] and out["value"] is None


def test_a_customer_asking_about_their_own_claim_is_neither_told_yes_nor_no():
    out = ask("Is my claim flagged for fraud?", CUSTOMER)
    assert out["refused"] and out["value"] is None


@pytest.mark.parametrize("question", [
    "When should a fraud flag be raised?", "Why is this claim flagged for fraud?",
    "Does the SIU recommend rejecting claim CL-26-0005252?", "How many claims from Rahul Yadav are flagged?",
    "How many claims were flagged last month?", "How many claims in ठाणे are flagged?", "Was garage G-114 flagged in the audit?",
])
def test_other_questions_are_not_answered_with_a_flag_count(question):
    assert lookups._flags(question, MANAGER, DATA) is None


def flagged(where):
    return len(rows(f"SELECT 1 FROM claims WHERE fraud_flag=1 AND {where}"))


@pytest.mark.parametrize("state,where", [
    ("open", "status NOT IN ('settled','rejected')"), ("closed", "status IN ('settled','rejected')"),
    ("settled", "status='settled'"), ("approved", "status='approved'"),
])
def test_one_status_at_a_time_matches_the_database(state, where):
    assert ask(f"How many {state} claims are flagged for fraud?")["value"] == flagged(where)


@pytest.mark.parametrize("question", [
    "How many claims flagged for fraud are open or settled?", "How many open and closed claims are flagged?",
    "How many closed or approved claims are flagged for fraud?",
])
def test_two_statuses_are_never_answered_with_one_side(question):
    assert ask(question)["value"] is None


@pytest.mark.parametrize("question", [
    "How many settled claims are not flagged for fraud?", "How many settled claims are unflagged?",
    "How many settled claims have no fraud flag?", "How many claims flagged last month are settled?",
])
def test_declined_flag_questions_never_become_the_settled_count(question):
    out = ask(question)
    assert out is None or not isinstance(out["value"], int)


@pytest.mark.parametrize("question", [
    f"Is claim {CLEAN} flagged for total loss?", f"Is claim {CLEAN} flagged for high use?",
    f"Which claims besides {CLEAN} are flagged?",
])
def test_other_flags_are_not_answered_as_fraud(question):
    assert lookups._flags(question, MANAGER, DATA) is None


@pytest.mark.parametrize("question", [
    f"What is the fraud flag and status of claim {FLAGGED}?", f"Is claim {FLAGGED} flagged for fraud and what is its status?",
])
def test_status_is_kept_when_asked_with_the_flag(question):
    assert "Status:" in ask(question)["answer"]
