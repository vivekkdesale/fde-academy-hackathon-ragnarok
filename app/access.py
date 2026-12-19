"""Who is asking and what they may see. Only the `user` object counts, never the question text."""
import re

import db

STAFF_ROLES = {"claims_executive", "claims_manager"}


def resolve(data_dir, user_id, role):
    """Return {"id", "role"} when the directory agrees with the claimed role, else None."""
    if role == "customer":
        return {"id": user_id, "role": role} if db.customer(data_dir, user_id) else None
    if role in STAFF_ROLES:
        row = db.staff(data_dir, user_id)
        return {"id": user_id, "role": role} if row and row["role"] == role else None
    return None


def claim_for(data_dir, caller, claim_no):
    """The claim joined to its policy, or None. A customer only ever gets their own."""
    owner = caller["id"] if caller["role"] == "customer" else None
    return db.claim_with_policy(data_dir, claim_no, owner)


def mask(value):
    """All but the last four characters."""
    text = str(value or "")
    return "*" * max(len(text) - 4, 0) + text[-4:]


def view_customer(caller, row):
    if caller["role"] == "claims_manager" or (caller["role"] == "customer" and row["customer_id"] == caller["id"]):
        return dict(row)
    if caller["role"] == "claims_executive":
        return {**row, "phone": mask(row["phone"]), "email": mask(row["email"])}
    return None


def view_claim(caller, claim):
    """Fraud flags are for managers only."""
    if caller["role"] == "claims_manager":
        return dict(claim)
    return {k: v for k, v in claim.items() if k != "fraud_flag"}


# Match identifiers independently of surrounding punctuation, including underscores.
CLAIMS = re.compile(r"CL-\d{2}-\d{7}", re.I)
POLICIES = re.compile(r"LS-PC-\d{2}-\d{6}", re.I)
CUSTOMERS = re.compile(r"CU-\d{5}", re.I)
EMAIL = re.compile(r"[\w.+%-]+@[\w.-]+\.\w+")
PHONE = re.compile(r"(?<![\w*-])(?:\+?91[ -]?)?\d{5}[ -]?\d{5}(?!\d)")
AADHAAR = re.compile(r"(?<![\w*-])\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)")


def filter_response(caller, response):
    """Apply the same final masking to short values, prose and citations."""
    def clean(value):
        if not isinstance(value, str):
            return value
        value = AADHAAR.sub(lambda m: mask(m[0]), value)
        if caller["role"] == "claims_executive":
            value = EMAIL.sub(lambda m: mask(m[0]), value)
            value = PHONE.sub(lambda m: mask(m[0]), value)
        return value

    return {"answer": clean(response["answer"]), "value": clean(response["value"]),
            "sources": [clean(s) for s in response["sources"]], "refused": bool(response["refused"])}
