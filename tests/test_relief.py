"""Relief from the intimation limit is read from the relief circulars: city, dates, days. Staff only."""
from pathlib import Path

import relief

DATA = str(Path(__file__).resolve().parents[1] / "data")
STAFF = {"role": "claims_executive", "id": "ST-003"}


def ask(q, caller=STAFF):
    return relief.route(q, caller, DATA)


def test_city_named_but_no_relief_dates_keeps_the_wording_limit():
    r = ask("Is there a relief from the intimation limit for flood claims in Kolhapur in November 2026?")
    assert "No relief circular covers Kolhapur" in r["answer"] and "48 hours" in r["answer"]
    assert any("2026-40" in s for s in r["sources"]) and not r["refused"]


def test_a_date_inside_a_relief_circular_gets_its_days():
    r = ask("Is there relief for flood claims in Kolhapur in August 2025?")
    assert "45 days" in r["answer"] and any("2025-17" in s for s in r["sources"])


def test_city_not_in_the_circular_gets_no_relief_even_in_its_dates():
    assert "No relief circular covers Pune" in ask("Is there relief for flood claims in Pune in August 2025?")["answer"]


def test_no_date_lists_the_circular_period():
    assert "20 July 2025 to 15 August 2025" in ask("Is there relief for flood claims in Sangli?")["answer"]


def test_customers_and_claim_questions_are_left_to_other_handlers():
    assert ask("Is there relief for flood claims in Kolhapur?", {"role": "customer", "id": "C1"}) is None
    assert ask("Is there relief for flood claim CL-26-0001534 in Kolhapur?") is None
