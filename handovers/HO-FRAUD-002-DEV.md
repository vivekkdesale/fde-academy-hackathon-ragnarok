HANDOVER_ID: HO-FRAUD-002-DEV
TASK_ID: FRAUD-002
FROM_AGENT: PM (t1j), acting as DEV
TO_AGENT: REV (t1p)
TIMESTAMP: 2026-12-19 16:49 IST
APPROVAL_REFERENCE: coordination/APPROVALS.md, row FRAUD-002: "approve G4 for FRAUD-002"
OBJECTIVE: Fix four fraud-chat points found in the role and edge-case check.
APPROVED_SCOPE: (1) flag removal answered as read-only; (2) "is it flagged?" keeps the claim; (3) "fraud cases", "suspicious claims" and Hinglish list wording; (4) flag and status answered together. Local copy only: no commit needed, NO push, NO deploy.
COMPLETED_WORK: app/app.py: FLAG_CHANGE and ASKING (change commands get the read-only refusal); follow-up substitution of the remembered claim via lookups.refers_back_to_flag. app/lookups.py: _reword and ALT_WORDS; "flagged" counts as the fraud field only when a claim number is named; fraud flag shown as yes/no instead of 1/0.
MODIFIED_FILES: app/app.py, app/lookups.py, tests/test_fraud_chat.py (new). Review with: git diff -- app (other modified files in the tree belong to another session; ignore them).
EVIDENCE: Role and edge script on a loopback public-mode copy, 53 checks across manager, executive, customer, CXO, anonymous, open API, lockout.
TEST_RESULTS: tests/ 308 PASS; evaluations/b4 33 PASS; official scorer on the local copy 107/110 (only E7a, the protected SIU file, as before); role and edge script 53 PASS, 0 FAIL.
OPEN_ISSUES: "CL 26 0001534 flagged?" (spaced claim number) is not_found; follow-up "and what is the payable amount?" is not_found (not a fraud point); POST /ask trusts the sent role (accepted at G7).
ASSUMPTIONS: A plain command to add, raise, remove or clear a flag is a change request for every role.
RISKS: New wording rules could catch an ordinary policy question or a non-command (please probe); follow-up must never cross users or conversations; no non-manager may learn a flag from any new wording.
RECOMMENDED_NEXT_ACTION: Independent review, record in reviews/FRAUD_002_REVIEW.md with PASS, PASS_WITH_OBSERVATIONS or CHANGES_REQUIRED.
HUMAN_APPROVAL_REQUIRED: Yes, for any commit push or deploy.
STATUS: READY_FOR_REVIEW

## Round 2 (16:52 IST)
COMPLETED_WORK: R1: "flagged" counts as the fraud field only when every other word is a plain lookup word. R2: add, raise, put, clear and the other verbs now need "flag" as their object; "flag status ..." is not a command. R3: "Flag claim X", "take the flag off", "flag remove karo", "flag hatao" are refused as read-only. R4: an answer about several claims clears the remembered claim.
MODIFIED_FILES: app/app.py, app/lookups.py, tests/test_fraud_chat.py
TEST_RESULTS: tests/ 332 PASS; evaluations/b4 33 PASS; official scorer 107/110 (only E7a); role script 53 PASS.
OPEN_ISSUES: "payable amount and fraud flag of claim X" returns only the amount (noted by REV, outside scope).
STATUS: READY_FOR_RE_REVIEW
