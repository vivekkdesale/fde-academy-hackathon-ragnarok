# HO-DEMO-UI-001-EXT

HANDOVER_ID: HO-DEMO-UI-001-EXT
TASK_ID: DEMO-UI-001 (proposed; not yet in TASK_BACKLOG.md)
FROM_AGENT: External Claude session (outside the Herdr team), prepared for the human owner
TO_AGENT: PM
TIMESTAMP: 19 Dec 2026, 07:50 IST
APPROVAL_REFERENCE: NONE. Needs "APPROVE G4 DEMO-UI-001" from the human, recorded in coordination/APPROVALS.md, before any file is added to the repo.
OBJECTIVE: Add a demo web UI for the video and judges: a customer website with a claim helpdesk chat, a staff login at /staff that opens a work dashboard, and an executive (CXO) view. The scored POST /ask contract must not change.
APPROVED_SCOPE: None yet. Proposed scope: add the three files in lanesure-demo-ui.zip under app/, add one line to app/app.py after the /ask route (`import demo_ui; demo_ui.install(app, ask, Ask, DATA_DIR)`), and add DEMO_* settings to app/.env (not committed).
COMPLETED_WORK: Built outside the repo: app/demo_ui.py (routes, sign-in, customer check, staff dashboard, live CXO metrics), app/cxo_snapshot.py (aggregate metrics), app/static/index.html (website, /staff login, dashboard, executive view). No repo file was changed.
MODIFIED_FILES: None in the repo. Proposed new files: app/demo_ui.py, app/cxo_snapshot.py, app/static/index.html. Proposed edit: app/app.py (one line).
EVIDENCE: Behaviour of each route, all read-only against data/database/lanesure_claims.db:
- Routes are off unless DEMO_SESSION_SECRET (32+ chars) is set, so the scorer and the hidden test see only /ask.
- The browser never sends a user id or role. The server takes them from the session and re-reads the role from staff/customers on every request (AGENTS.md rule 2).
- Customer: no account. Customer ID + policy number + vehicle registration checked against policies (04_Claims_Desk_SOP.docx section 2). Same error for any mismatch; 5 failures per IP lock for 15 minutes.
- Staff accounts map to staff records; only claims_executive and claims_manager get the claims desk. head_of_claims and demo-only CXO/observer accounts get the executive view only and cannot call /ask. Other roles (surveyor) are refused.
- /demo/staff/dashboard: open-claim counts and the 100 newest open claims. No contact details. fraud_flag included only for claims_manager (SOP section 7).
- /demo/summary (stakeholders only): aggregates only, recomputed live (10 s cache), each metric labelled measured / proxy / partly measured / assumed, with definition, date range and source.
- Parameterised, allow-listed SELECTs only; SQLite opened with mode=ro (AGENTS.md rule 1). Passwords stored as PBKDF2 hashes; signed HttpOnly SameSite=Strict cookie.
TEST_RESULTS: Run by the external session against a stand-in /ask (NOT the team's app.py), with the real read-only database:
- PASS: not signed in -> 401; wrong password -> 401; surveyor -> 403; tampered cookie -> 401.
- PASS: executive sends role claims_manager in the request body -> ignored, SIU question refused.
- PASS: customer check with correct details (spaces and lower case accepted) -> own claims only; wrong registration or another customer's policy -> same refusal.
- PASS: dashboard -> 324 open claims; executive gets no fraud_flag field; manager gets it (4 of the newest 100 flagged); CXO and customer -> 403.
- PASS: CXO view on a scratch copy of the database updated from 1,150 to 1,151 claims after a test row was added (scratch copy deleted afterwards; real data untouched).
- PASS: scored /ask unchanged.
- PASS: page in headless Chrome at 1360 px and 390 px, no script errors, no horizontal overflow.
- NOT_EXECUTED: against the team's own app.py and models; voice input in a real browser; tools/score.py with the UI installed.
OPEN_ISSUES:
- CXO metric definitions are this demo's own and not validated with the business. Turnaround is a proxy (no last-document date in the data). Reopened claims, ingestion coverage and real operating cost are not available.
- The dashboard reads claim rows directly from the database, which changes the owner's earlier "only /ask answers on the claims page" rule; the owner chose this on 19 Dec 07:35.
- The customer website copy follows the policy wording, not the brochure or FAQ (both contain known traps).
ASSUMPTIONS: App runs on 127.0.0.1:18741 during testing. app/app.py keeps the names `app`, `ask`, `Ask` and `DATA_DIR`. Demo users: ST-003, ST-004 (executive), ST-031, ST-032 (manager), ST-036 (head of claims), plus demo-only CXO and observer accounts.
RISKS: New routes on the deployed service (keep DEMO_SESSION_SECRET unset where they are not wanted). Set DEMO_COOKIE_SECURE=1 when served over HTTPS. Staff names from the fictional staff table appear on screen.
RECOMMENDED_NEXT_ACTION: PM asks the human for G4 on DEMO-UI-001; on approval, DEV adds the files and the app.py line, QA re-runs the tests above against the real app.py and runs tools/score.py to confirm no score change.
HUMAN_APPROVAL_REQUIRED: YES (G4 for implementation; separately for any deploy or push)
STATUS: READY_FOR_PM_REVIEW
