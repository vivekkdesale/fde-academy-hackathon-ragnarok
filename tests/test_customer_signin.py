"""A customer signs in with the car registration number and the mobile number on record, and only then."""
import json
import sqlite3
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import demo_ui

DATA = Path(__file__).resolve().parents[1] / "data"
PLATE, OWNER = "TS09HY6441", "CU-10046"
VERIFY = "/demo/customer/verify"


def phone_of(where="u.customer_id = ?", value=OWNER):
    con = sqlite3.connect(f"file:{DATA / 'database' / 'lanesure_claims.db'}?mode=ro", uri=True)
    try:
        return con.execute(f"SELECT u.phone FROM customers u WHERE {where}", (value,)).fetchone()[0]
    finally:
        con.close()


@pytest.fixture
def c(monkeypatch):
    monkeypatch.setenv("DEMO_SESSION_SECRET", "test-only-secret-0123456789abcdefghij")
    monkeypatch.setenv("DEMO_ACCOUNTS", json.dumps({}))
    monkeypatch.delenv("DEMO_COOKIE_SECURE", raising=False)
    monkeypatch.setattr(demo_ui.time, "sleep", lambda s: None)
    app = FastAPI()
    demo_ui.install(app, lambda req: {}, dict, str(DATA))
    return TestClient(app)


def last10(phone):
    return "".join(ch for ch in phone if ch.isdigit())[-10:]


def test_both_details_give_the_customer_id_and_claim_ids(c):
    assert c.post(VERIFY, json={"registration_no": PLATE, "phone": phone_of()}).status_code == 200
    assert c.get("/demo/me").json()["user_id"] == OWNER
    assert c.get("/demo/customer/claims").json()["claims"][0]["claim_no"].startswith("CL-26-")


@pytest.mark.parametrize("shape", [
    lambda p: ("ts09 hy-6441", last10(p)),
    lambda p: (PLATE, "0" + last10(p)),
    lambda p: (PLATE, f"+91-{last10(p)[:5]} {last10(p)[5:]}"),
])
def test_spacing_case_and_country_code_do_not_matter(c, shape):
    plate, phone = shape(phone_of())
    assert c.post(VERIFY, json={"registration_no": plate, "phone": phone}).status_code == 200


@pytest.mark.parametrize("body", [
    lambda: {"registration_no": PLATE, "phone": phone_of("u.customer_id != ?")},  # someone else's number
    lambda: {"registration_no": "MH00ZZ0000", "phone": phone_of()},               # no such car
    lambda: {"registration_no": PLATE, "phone": last10(phone_of())[1:]},          # nine digits
    lambda: {"registration_no": PLATE, "phone": "0000000000"},
    lambda: {"registration_no": "' OR 1=1 --", "phone": phone_of()},
])
def test_a_wrong_detail_is_refused_and_opens_nothing(c, body):
    reply = c.post(VERIFY, json=body())
    assert reply.status_code == 401
    assert reply.json()["detail"].startswith("Those details don't match")
    assert c.get("/demo/customer/claims").status_code == 401


def test_the_old_details_alone_no_longer_sign_in(c):
    old = {"customer_id": OWNER, "policy_no": "LS-PC-26-004232", "registration_no": PLATE}
    assert c.post(VERIFY, json=old).status_code == 422


def test_five_wrong_tries_lock_even_the_right_answer(c):
    for _ in range(5):
        assert c.post(VERIFY, json={"registration_no": PLATE, "phone": "0000000000"}).status_code == 401
    assert c.post(VERIFY, json={"registration_no": PLATE, "phone": phone_of()}).status_code == 429
