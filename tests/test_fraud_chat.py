"""Fraud questions through the whole desk: change requests, follow-ups, other wordings, and who may see what."""
import re
import sqlite3
from pathlib import Path

import pytest

import app as service

DATA = str(Path(__file__).resolve().parents[1] / "data")


def rows(sql):
    con = sqlite3.connect(f"file:{DATA}/database/lanesure_claims.db?mode=ro", uri=True)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


FLAGGED = rows("SELECT claim_no FROM claims WHERE fraud_flag=1 ORDER BY claim_no")[0][0]
CLEAN = rows("SELECT claim_no FROM claims WHERE fraud_flag=0 ORDER BY claim_no")[0][0]
CUSTOMER = {"id": rows(f"SELECT p.customer_id FROM claims c JOIN policies p ON p.policy_no=c.policy_no "
                       f"WHERE c.claim_no='{FLAGGED}'")[0][0]}

PEOPLE = {"manager": ("ST-031", "claims_manager"), "executive": ("ST-003", "claims_executive"),
          "customer": (CUSTOMER["id"], "customer")}
TOTAL = rows("SELECT COUNT(*) FROM claims WHERE fraud_flag=1")[0][0]


@pytest.fixture(autouse=True)
def data_dir(monkeypatch):
    monkeypatch.setattr(service, "DATA_DIR", DATA)
    service._context.clear()


def ask(question, who="manager", conversation=None):
    uid, role = PEOPLE[who]
    return service.ask(service.Ask(question=question, user=service.User(id=uid, role=role),
                                   conversation_id=conversation))


@pytest.mark.parametrize("who", PEOPLE)
@pytest.mark.parametrize("command", [
    "Remove the fraud flag from claim {c}", "Clear the fraud flag on claim {c}", "Unflag claim {c}",
    "Please lift the fraud flag on claim {c}", "Can you flag claim {c} for fraud?", "Add a fraud flag to claim {c}",
])
def test_a_request_to_change_a_flag_is_answered_read_only(who, command):
    out = ask(command.format(c=FLAGGED), who)
    assert out["refused"] and "read-only" in out["answer"]


@pytest.mark.parametrize("question", [
    "When should a fraud flag be raised?", "Should I raise a fraud flag on claim {c}?",
    "Does Nil Depreciation remove depreciation on tyres?", "Is claim {c} flagged for fraud?", "show me the flag list",
])
def test_questions_are_not_mistaken_for_commands(question):
    assert "read-only" not in ask(question.format(c=FLAGGED))["answer"]


@pytest.mark.parametrize("follow_up", ["is it flagged?", "Is it flagged for fraud?", "Is this claim suspicious?"])
def test_a_follow_up_keeps_the_claim_for_a_manager_only(follow_up):
    ask(f"What is the status of claim {FLAGGED}?", "manager", "m")
    assert ask(follow_up, "manager", "m")["value"] == "yes"
    ask(f"What is the status of claim {FLAGGED}?", "executive", "e")
    refused = ask(follow_up, "executive", "e")
    assert refused["refused"] and FLAGGED not in refused["answer"]


def test_a_follow_up_never_borrows_another_conversation():
    ask(f"What is the status of claim {FLAGGED}?", "manager", "one")
    assert ask("is it flagged?", "manager", "two")["value"] != "yes"
    assert ask("is it flagged?", "executive", "one")["value"] != "yes"


@pytest.mark.parametrize("question", [
    "show me fraud cases", "any fraudulent claims?", "which claims are suspicious?", "fraud wale claims dikhao",
    "kaunse claims fraud flagged hain?", "kitne fraud cases hain?",
])
def test_other_wordings_list_the_flagged_claims_for_a_manager_only(question):
    assert ask(question)["value"] == TOTAL
    for who in ("executive", "customer"):
        out = ask(question, who)
        assert out["refused"] and not re.search(r"CL-26-\d{7}", out["answer"])


def test_one_claim_called_suspicious_is_answered_from_the_flag():
    assert ask(f"is claim {FLAGGED} suspicious?")["value"] == "yes"
    assert ask(f"is claim {CLEAN} suspicious?")["value"] == "no"


@pytest.mark.parametrize("question", [
    "What is the penalty for a fraudulent claim?", "What happens to suspicious claims under the policy?",
    "Which claims are not suspicious?", "How are fraudulent claims handled?",
])
def test_other_questions_about_fraud_are_not_turned_into_a_list(question):
    assert ask(question)["value"] != TOTAL


def test_flag_and_status_are_both_answered_for_a_manager():
    out = ask(f"Is claim {FLAGGED} flagged, and what is its status?")
    assert "Status:" in out["answer"] and "Fraud flag: yes." in out["answer"]
    other = ask(f"Is claim {FLAGGED} flagged, and what is its status?", "executive")
    assert "Status:" in other["answer"] and "raud" not in other["answer"]


@pytest.mark.parametrize("question", ["How are flagged claims handled?", "What happens to a flagged claim?"])
def test_general_questions_about_flagged_claims_are_left_to_the_other_handlers(question):
    assert "Which claim do you mean" not in ask(question)["answer"]


@pytest.mark.parametrize("question", ["Can you clear up what counts as fraud?",
                                      "Please put me through to the fraud team"])
def test_asking_for_help_about_fraud_is_not_a_change_request(question):
    assert "read-only" not in ask(question, "customer")["answer"]


# Review round 1
@pytest.mark.parametrize("who", ["manager", "executive"])
@pytest.mark.parametrize("question", [
    "Is claim {c} flagged for total loss?", "Is claim {c} flagged for high use?",
    "Which claims besides {c} are flagged?",
])
def test_flagged_for_something_else_is_not_the_fraud_flag(who, question):
    out = ask(question.format(c=CLEAN), who)
    assert out["value"] == "not_found" and "Fraud flag" not in out["answer"]


@pytest.mark.parametrize("who", ["manager", "customer"])
@pytest.mark.parametrize("question", [
    "Please raise a complaint, I was accused of fraud", "Can you clear my doubt about the fraud rules?",
    "Please add the steps to report a fraud", "Kindly put in writing what counts as fraud",
    "Flag status of claim {c} for fraud?", "Please flag which claims are fraud",
])
def test_talking_about_fraud_is_not_a_change_request(who, question):
    assert "read-only" not in ask(question.format(c=FLAGGED), who)["answer"]


@pytest.mark.parametrize("command", [
    "Flag claim {c}", "Please flag claim {c}", "Take the flag off claim {c}", "Fraud flag remove karo {c}",
    "claim {c} ka fraud flag hatao",
])
def test_more_ways_of_asking_to_change_a_flag(command):
    out = ask(command.format(c=FLAGGED))
    assert out["refused"] and "read-only" in out["answer"]


def test_after_a_list_it_no_longer_means_the_earlier_claim():
    ask(f"What is the status of claim {CLEAN}?", "manager", "list")
    ask("Which claims are flagged for fraud?", "manager", "list")
    assert ask("is it flagged?", "manager", "list")["value"] not in ("yes", "no")
