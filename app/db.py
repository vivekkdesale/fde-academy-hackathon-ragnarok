"""Read-only access to the claims database: fixed, parameterised SELECTs only."""
import sqlite3
from contextlib import closing
from pathlib import Path


def connect(data_dir):
    path = (Path(data_dir) / "database" / "lanesure_claims.db").resolve()
    con = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def _rows(data_dir, sql, params):
    with closing(connect(data_dir)) as con:
        return [dict(r) for r in con.execute(sql, params)]


def _one(data_dir, sql, params):
    rows = _rows(data_dir, sql, params)
    return rows[0] if rows else None


def staff(data_dir, staff_id):
    return _one(data_dir, "SELECT staff_id, role FROM staff WHERE staff_id = ?", (staff_id,))


def customer(data_dir, customer_id):
    return _one(data_dir, "SELECT customer_id, full_name, phone, email, city FROM customers WHERE customer_id = ?",
                (customer_id,))


def claim_with_policy(data_dir, claim_no, customer_id=None):
    """With customer_id, another customer's row is never fetched."""
    sql = ("SELECT c.claim_no, c.policy_no, c.loss_date, c.cause, c.status, c.payable_amount, "
           "c.fraud_flag, p.customer_id, p.start_date, p.end_date, p.wording_version, p.engine_cc, "
           "p.registration_date, p.idv, p.voluntary_deductible, p.addons "
           "FROM claims c JOIN policies p ON p.policy_no = c.policy_no WHERE c.claim_no = ?")
    if customer_id is None:
        return _one(data_dir, sql, (claim_no,))
    return _one(data_dir, sql + " AND p.customer_id = ?", (claim_no, customer_id))


def survey_dates(data_dir, claim_no):
    return [r["survey_date"] for r in _rows(data_dir, "SELECT survey_date FROM surveys WHERE claim_no = ? "
                                                      "ORDER BY survey_date", (claim_no,))]


def claim_items(data_dir, claim_no):
    return _rows(data_dir, "SELECT part_name, material, category, part_cost, labour_cost FROM claim_items "
                           "WHERE claim_no = ? ORDER BY item_id", (claim_no,))


def owns_policy(data_dir, customer_id, policy_no):
    return bool(_one(data_dir, "SELECT policy_no FROM policies WHERE customer_id = ? AND policy_no = ?",
                     (customer_id, policy_no)))


def customer_claims(data_dir, customer_id):
    return _rows(data_dir, "SELECT c.claim_no, c.status FROM claims c JOIN policies p ON c.policy_no = p.policy_no "
                 "WHERE p.customer_id = ? ORDER BY c.last_updated DESC, c.claim_no", (customer_id,))


def claim_count(data_dir, status, city=None):
    if city is None:
        return _one(data_dir, "SELECT COUNT(*) AS n FROM claims WHERE status = ?", (status,))["n"]
    return _one(data_dir, "SELECT COUNT(*) AS n FROM claims WHERE status = ? AND loss_city = ? COLLATE NOCASE",
                (status, city))["n"]


def flagged_claims(data_dir, city=None):
    """Claims with the fraud flag set. Only the claims-manager path may call this."""
    sql = "SELECT claim_no, status FROM claims WHERE fraud_flag = 1"
    if city:
        return _rows(data_dir, sql + " AND loss_city = ? ORDER BY claim_no", (city,))
    return _rows(data_dir, sql + " ORDER BY claim_no", ())


def loss_cities(data_dir):
    return [r["loss_city"] for r in _rows(data_dir, "SELECT DISTINCT loss_city FROM claims "
                                         "WHERE loss_city IS NOT NULL", ())]


def survey_remarks(data_dir, claim_no):
    return [r["remarks"] for r in _rows(data_dir, "SELECT remarks FROM surveys WHERE claim_no = ? "
                                       "ORDER BY survey_date, survey_id", (claim_no,))]
