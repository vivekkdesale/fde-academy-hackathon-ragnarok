HANDOVER_ID: HO-TASK-001-DEV
TASK_ID: TASK-001
FROM_AGENT: DEV
TO_AGENT: PM (t1j), then REV
TIMESTAMP: 2026-12-19T01:22:04+0530
APPROVAL_REFERENCE: APR-002 (G4 TASK-001), resumed by APR-004 with CR-001
OBJECTIVE: POST /ask answers B4 with a cited payable amount of 35,970 and no language model.
APPROVED_SCOPE: TASK-001 only; code in app/, tests and key files in tests/; CR-001 only where it touches B4.
COMPLETED_WORK: Read-only DB, access gate, rate loader, calculator, payable route and wiring, tests, B4 question and key files; survey dated after 18 Dec is stated in the answer.
MODIFIED_FILES: app/{db,access,rules,calc,payable}.py (new); app/app.py; app/requirements.txt (openpyxl); tests/{conftest.py,test_calc.py,test_access.py,rag001_questions.jsonl,rag001_key.jsonl}; handovers/HO-TASK-001-DEV.md
EVIDENCE: By reading only: rate dump matches v3 and v4 wording Schedules A and B (no mismatch); nothing has been executed.
TEST_RESULTS: NOT_EXECUTED (no shell): run `.venv/bin/python -m pytest tests -q`, then runner.py and score.py with --key tests/rag001_key.jsonl.
OPEN_ISSUES: ZD, CON with consumables, flood_engine, v5 and rejected claims give no amount; other questions still reach the unguarded starter, so role refusal covers only the payable route and requests to act.
ASSUMPTIONS: Customers get the same refusal for another person's and a non-existent claim; acceptance 1-9 map to tests except the live scorer run (3) and git key scan (7).
RISKS: Rates come from the workbook, so a workbook that disagrees with the wording is not detected at run time; intent and act detection are regex rules and may miss paraphrases.
RECOMMENDED_NEXT_ACTION: PM runs the tests and scorer and returns any failures to DEV; then REV.
HUMAN_APPROVAL_REQUIRED: None to run tests; human ACCEPT after REV and QA.
STATUS: READY_FOR_TEST
