# LaneSure UI transfer to Claude Code

HANDOVER_ID: HO-DEMO-UI-001-PM
TASK_ID: DEMO-UI-001
FROM_AGENT: Codex PM
TO_AGENT: Claude Code PM, same working tree
TIMESTAMP: 2026-12-19 IST, following external handover at 07:50
APPROVAL_REFERENCE: G4 DEMO-UI-001 pending at transfer. Check coordination/APPROVALS.md for subsequent decisions.
OBJECTIVE: Integrate the supplied LaneSure customer, staff and CXO views into the existing claims intelligence app.
APPROVED_SCOPE: Handoff and review only. Keep ZIP closed until human approval. Only PM records the owner's exact approval. Only DEV extracts after approval.
COMPLETED_WORK: Both files copied byte-for-byte. PM reviewed handovers/HO-DEMO-UI-001-EXT.md and identified overlap with existing routes and files.
MODIFIED_FILES: lanesure-demo-ui.zip, both DEMO-UI-001 handovers, coordination/STATUS.md. No application edits during transfer.
EVIDENCE: Read AGENTS.md, agents/PM.md, latest coordination/STATUS.md entry and external handover. Check git status and live Herdr ownership before assigning. Preserve uncommitted files. Root HANDOFF.md is historical.
TEST_RESULTS: Prior local baseline 169 tests passed, evaluations/LOCAL_SCORECARD.md 107/110 API, 43/44 API scenarios. External UI used a stand-in. Integrated UI, headed Playwright and scorer regression NOT_EXECUTED. E7a blocked, D9 real voice/video unverified.
OPEN_ISSUES: Existing app/static/index.html and / already serve the desk. app/app.py has /login, /session, /logout, /dictate and /ask. Distinguish internal ask(req) from HTTP authentication. Confirm dashboard read-only access and customer verification scope with owner. Preserve open B4 eligibility review and existing backlog.
ASSUMPTIONS: Same local checkout. No secrets or confidential files to be pasted into chat.
RISKS: Blind extraction overwrites UI. Avoid competing sessions, role escalation, exposed scorer mode and loss of offline dictation. CXO proxies remain labelled.
RECOMMENDED_NEXT_ACTION: Check approval first. If absent, ask in plain language for APPROVE G4 DEMO-UI-001. After approval DEV stages separately and merges. Independent REV checks access and privacy. QA tests real demo login, role isolation, logout, voice and mobile in headed Playwright, then runs tests and official runner/score in isolated loopback DESK_MODE=scorer with HF_HOME=$PWD/.venv/hf, HF_HUB_OFFLINE=1 and LLM_CHAIN empty. Report regressions and request human acceptance.
HUMAN_APPROVAL_REQUIRED: YES. No push, deployment, spend or submission authorized.
STATUS: AWAITING G4
