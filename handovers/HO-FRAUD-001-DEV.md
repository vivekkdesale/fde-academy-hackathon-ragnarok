HANDOVER_ID: HO-FRAUD-001-DEV
TASK_ID: FRAUD-001
FROM_AGENT: PM (did the DEV work)
TO_AGENT: REV
TIMESTAMP: 19 Dec 2026 13:42 IST
APPROVAL_REFERENCE: coordination/APPROVALS.md, "APPROVE G4 FRAUD-001, push and deploy".
OBJECTIVE: A claims manager can ask which or how many claims are flagged for fraud, and get a plain yes or no for one claim.
APPROVED_SCOPE: Claims managers only; executives and customers refused; the protected SIU file stays unopened.
COMPLETED_WORK: app/lookups.py _flags() and app/db.py flagged_claims(). Also your two LOW items from UI-DOCK-001: F7 (non-Latin words decline) and F8 (clearAll and customer restart abort voice recording).
MODIFIED_FILES: app/lookups.py, app/db.py, app/cxo_snapshot.py, app/static/lanesure.html, tests/test_fraud_flags.py (new), tests/test_cxo_agent.py
EVIDENCE: .venv/dock_review/dock.diff
TEST_RESULTS: With DESK_MODE=scorer, run separately: tests/ 215 PASS, evaluations/b4 33 PASS. Page script syntax PASS.
OPEN_ISSUES: The flag answer gives no reason; the database records none.
ASSUMPTIONS: "Open" means any status except settled and rejected.
RISKS: POST /ask is public and trusts the sent role (accepted at G7, DEMO-UI-001 D1), so anyone claiming to be a manager can now list the flagged claim numbers in this synthetic data. Before, they could ask one claim at a time.
RECOMMENDED_NEXT_ACTION: Check that no non-manager learns a flag and no question gets a wrong flag count. Write reviews/FRAUD_001_REVIEW.md with PASS, PASS_WITH_OBSERVATIONS or CHANGES_REQUIRED.
HUMAN_APPROVAL_REQUIRED: No further gate if the review passes.
STATUS: READY_FOR_REVIEW
