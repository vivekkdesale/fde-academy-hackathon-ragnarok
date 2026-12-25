"""Flood cover: answered from the policy's own wording, for its own holder, without promising money."""
from pathlib import Path

import pytest

import app as desk
import flood_cover

DATA = str(Path(__file__).resolve().parents[1] / "data")


def ask(question, uid="CU-10002", role="customer"):
    return desk._dispatch(desk.Ask(question=question, user={"id": uid, "role": role}),
                          {"id": uid, "role": role}, DATA)


@pytest.mark.parametrize("question", [
    "my car lost in flood. is it cover in Insurance ?",
    "Is flood damage covered?",
    "my car was washed away in flood, will I get money?",
    "meri gaadi flood mein beh gayi, insurance milega?",
    "Car is waterlogged, can I claim?",
])
def test_a_customer_is_told_flood_is_covered(question):
    got = ask(question)
    assert got["value"] == "yes" and not got["refused"]
    assert "MH11EU8517: Engine Protect is on this policy" in got["answer"]
    assert "within 48 hours" in got["answer"] and "₹" not in got["answer"]
    assert "15_Policy_Wording" not in str(got["sources"])  # this policy is on v4
    assert got["sources"] == ["01_Policy_Wording_Private_Car_v4.pdf, clauses C1, C7, E4 and F1", "database: policies"]


def test_every_car_is_listed_with_its_own_add_on_and_reporting_period():
    got = ask("Is flood covered?", "CU-10005")
    assert "GA07ZP5445: Engine Protect is not on" in got["answer"]
    assert "GA07FL4775: Engine Protect is not on" in got["answer"]
    assert "within 7 days" in got["answer"]  # both are v3 policies


def test_an_engine_question_is_not_answered_yes():
    got = ask("Is engine damage from flood covered?", "CU-10005")
    assert got["value"] is None and got["answer"].startswith("Engine damage caused by water")


def test_staff_get_the_current_wording_and_no_customer_data():
    got = ask("Is flood damage covered?", "ST-001", "claims_executive")
    assert got["value"] == "yes" and "database" not in str(got["sources"])
    assert got["sources"][0].startswith("15_Policy_Wording")


def test_another_customers_policy_is_refused():
    assert ask("Is flood covered on LS-PC-26-004025?")["refused"]


@pytest.mark.parametrize("question", [
    "How much will you pay for flood damage?",
    "Is flood and theft covered?",
    "Is my house covered for flood?",
    "Which claims are flood claims covered?",
    "What is the flood relief period for reporting a claim?",
    "Is claim CL-26-0001998 covered for flood?",
    "Is theft covered?",
])
def test_other_questions_are_left_alone(question):
    assert flood_cover.route(question, {"id": "CU-10002", "role": "customer"}, DATA) is None
