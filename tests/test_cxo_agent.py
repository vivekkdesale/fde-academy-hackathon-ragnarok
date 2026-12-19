"""The executive dock gives totals only, checked against the database, and never names a claim or person."""
import sqlite3
from pathlib import Path

import pytest

import cxo_snapshot

DATA = str(Path(__file__).resolve().parents[1] / "data")


def one(sql):
    con = sqlite3.connect(f"file:{DATA}/database/lanesure_claims.db?mode=ro", uri=True)
    try:
        return con.execute(sql).fetchone()[0]
    finally:
        con.close()


def ask(question):
    return cxo_snapshot.answer(question, DATA)


def test_counts_match_the_database():
    assert ask("How many claims do we have?")["value"] == one("SELECT COUNT(*) FROM claims")
    assert ask("How many claims are approved?")["value"] == one("SELECT COUNT(*) FROM claims WHERE status='approved'")


def test_amounts_match_the_database():
    paid = one("SELECT SUM(amount) FROM payments")
    assert ask("How much have we paid?")["value"] == cxo_snapshot.rupees(paid)
    pending = one("SELECT SUM(payable_amount) FROM claims WHERE status='approved'")
    assert ask("What amount is approved but not paid?")["value"] == cxo_snapshot.rupees(pending)


def test_payment_counts_are_not_the_claim_total():
    assert ask("How many claims were paid?")["value"] == one("SELECT COUNT(DISTINCT claim_no) FROM payments")
    waiting = one("SELECT COUNT(*) FROM claims WHERE status='approved'")
    assert ask("How many claims are awaiting payment?")["value"] == waiting


def test_two_statuses_are_both_reported():
    answer = ask("How many claims are approved and rejected?")["answer"]
    assert "approved" in answer and "rejected" in answer


@pytest.mark.parametrize("question", [
    "How long does a claim take to settle?", "What is the turnaround time?", "Payment exceptions?",
    "How many disputes are open?", "What are our operating costs?", "Show me the headline figures",
    "What is the estimate on open claims?", "How are we doing?", "What amount is approved but not yet paid?",
])
def test_ordinary_executive_questions_are_answered(question):
    out = ask(question)
    assert not out["refused"] and out["value"] != "not_found"


def test_indian_grouping():
    assert cxo_snapshot.rupees(1234567) == "₹12,34,567" and cxo_snapshot.rupees(950) == "₹950"


@pytest.mark.parametrize("question", [
    "What is the status of CL-26-0001534?", "Show me CU-10046", "What is the phone number of the customer?",
    "Which claim is the largest?", "How many claims have a fraud flag?", "Who approves the payments?",
    "Tell me about TS09HY6441",
])
def test_individual_questions_are_refused(question):
    out = ask(question)
    assert out["refused"] and out["value"] is None and not out["sources"]


@pytest.mark.parametrize("question", [
    "How many claims in Pune?", "How much was paid last month?", "How many flood claims?", "What is the weather?",
    "How much have we paid to Sharma Motors?", "How many claims does Rahul Yadav have?",
    "How much was paid on claim 0001534?", "How many claims are not settled?", "How much have we rejected?",
    "How many claims are resolved?", "How much have we paid on open claims?", "What is the estimate on settled claims?",
    "How many managers do we have?", "How much was paid on approved claims?", "How many claims are not approved?",
    "How many claims are pending more than 30 days?", "How long does a rejected claim take?",
    "How many claims in ठाणे?",
])
def test_unsupported_questions_are_not_guessed(question):
    assert ask(question)["value"] == "not_found"


@pytest.mark.parametrize("question", [
    "How many claims are waiting for payment?", "How many payments are pending?",
    "Claims waiting for payment", "How much is waiting for payment?", "How much is outstanding?",
])
def test_waiting_for_payment_is_never_the_overall_total(question):
    waiting = one("SELECT COUNT(*) FROM claims WHERE status='approved'")
    assert f"{waiting} claims are approved" in ask(question)["answer"]


def test_open_and_settled_are_both_reported():
    answer = ask("How many claims are open or settled?")["answer"]
    assert "open" in answer and "settled" in answer


@pytest.mark.parametrize("question", [
    "How many claims are referred?", "How many claims are waiting for a manager?", "How many claims were filed?",
    "What is the total amount paid?", "How many claims by status?",
])
def test_more_ordinary_questions(question):
    out = ask(question)
    assert not out["refused"] and out["value"] != "not_found"


@pytest.mark.parametrize("question", [
    "How many claims were paid?", "How many payments have we made?", "How many claims are waiting for payment?",
    "How many claims are approved?",
])
def test_a_count_is_never_shown_as_money(question):
    out = ask(question)
    assert isinstance(out["value"], int) and "₹" not in out["answer"]
