"""The customer chat gets a short answer; staff and the scored /ask keep the full working."""
from demo_ui import plain_for_customer

LONG = ("LaneSure will pay ₹29,450 on claim CL-26-0001534, subject to approval. Wording v3 applies (clause A2). "
        "Parts after depreciation: Radiator (metal) ₹7,300 less 0%.")


def test_payable_is_short_and_has_no_clause_codes():
    out = plain_for_customer({"answer": LONG, "value": 29450, "refused": False, "sources": [
        "01_Policy_Wording_Private_Car_v3.pdf, clause A2", "database: claims"]}, lambda c: "surveyed")
    assert out["answer"] == "Claim CL-26-0001534 has been inspected. We expect to pay ₹29,450, once approved."
    assert "clause" not in out["answer"] and "depreciation" not in out["answer"]
    assert out["sources"] == [] and out["value"] == 29450


def test_rejected_claim_shows_no_amount():
    out = plain_for_customer({"answer": LONG, "value": 29450, "sources": []}, lambda c: "rejected")
    assert out["value"] is None and "₹" not in out["answer"]


def test_refusal_is_unchanged():
    refusal = {"answer": "I can only discuss claims you are authorised to see.", "value": None,
               "refused": True, "sources": []}
    assert plain_for_customer(refusal, lambda c: None) == refusal
