HANDOVER_ID: HO-CUST-SIMPLE-001-DEV
TASK_ID: CUST-SIMPLE-001
FROM_AGENT: PM (did the implementation)
TO_AGENT: REV
TIMESTAMP: 19 Dec 2026, afternoon IST
APPROVAL_REFERENCE: coordination/APPROVALS.md, "APPROVE G4 CUST-SIMPLE-001, push and deploy"

OBJECTIVE: A simpler customer sign-in on the website: car registration number and mobile number.

APPROVED_SCOPE: Those two details replace Customer ID and policy number; Customer ID and claim IDs shown only
if both match; refused with a plain message otherwise.

COMPLETED_WORK: /demo/customer/verify takes registration_no and phone, matches the plate to one customer
with a parameterised SELECT and compares the last ten digits of the phone. One message for every mismatch;
existing lockout (5 per 15 minutes per address) unchanged. Helpdesk asks the two questions, then shows the
Customer ID and claim IDs.

MODIFIED_FILES: app/demo_ui.py, app/static/lanesure.html, tests/test_customer_signin.py (new),
tests/test_voice.py (sign-in helper), README.md (the demo sign-in sentence only), DECISIONS.md,
coordination/APPROVALS.md

EVIDENCE: see TEST_RESULTS.

TEST_RESULTS: tests/ 265 PASS, evaluations/b4 33 PASS, page script syntax PASS. Browser check: run by PM
after this handover. Official scorer: NOT_EXECUTED for this change (/ask is untouched).

OPEN_ISSUES: Departs from Claims Desk SOP section 2 (policy number and registration); the owner was told.
README.md also holds another session's uncommitted edits, not part of this task. VOICE-001 live defect stays
deferred by the owner; do not review app/dictation.py here.

ASSUMPTIONS: A registration number belongs to one customer (true for all 3,000 policies in the kit).

RISKS: Weaker than a one-time code: whoever knows both details can sign in. The lockout is per address only.

RECOMMENDED_NEXT_ACTION: REV reviews; on pass, commit, push, deploy.

HUMAN_APPROVAL_REQUIRED: none beyond the recorded one.

STATUS: READY_FOR_REVIEW
