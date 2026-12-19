HANDOVER_ID: HO-VOICE-001-DEV
TASK_ID: VOICE-001
FROM_AGENT: PM (did the implementation)
TO_AGENT: REV
TIMESTAMP: 19 Dec 2026, afternoon IST
APPROVAL_REFERENCE: coordination/APPROVALS.md, "APPROVE G4 VOICE-001, push and deploy"

OBJECTIVE: No speech data to a speech vendor. Mic audio is transcribed on our own server; answers are read
aloud only with voices installed on the device.

APPROVED_SCOPE: faster-whisper already in the app (not Speaches); on-device read-aloud; README Voice section.

COMPLETED_WORK: Browser records up to 15 s, converts to 16 kHz mono PCM and posts it to POST /demo/dictate
(session required, size limits, one at a time, nothing saved). Spoken claim numbers are written as
CL-yy-nnnnnnn only when all nine digits were heard. The text is placed in the box for the user to check and
send; it is not sent on its own. Online voices are never used. CXO, staff and customer share the flow.

MODIFIED_FILES: app/dictation.py, app/demo_ui.py, app/static/lanesure.html, tests/test_voice.py (new),
README.md (Voice section and one Known-limits line only), DECISIONS.md, coordination/APPROVALS.md

EVIDENCE: End to end in Chromium on a loopback public-mode copy, with a macOS "say" clip fed in as the
microphone: manager heard claim CL-26-0001534 and got "surveyed"; CXO got 60 for claims waiting for payment;
a verified customer got "surveyed"; the customer mic refuses before verification. Read-aloud picked a local
voice (Rishi, en-IN). No request went to a speech host (the page still loads Google Fonts, as before).

TEST_RESULTS: tests/ 245 PASS, evaluations/b4 33 PASS. Official scorer: NOT_EXECUTED for this change
(/ask is untouched). A real microphone: NOT_EXECUTED.

OPEN_ISSUES: README.md also holds another session's uncommitted edits ("Who it is for" and the diagram);
they are not part of this task and will not be committed with it.

ASSUMPTIONS: Cloud Run 2 GiB, as in deploy.sh, is enough for the dictation model.

RISKS: tiny.en can mishear; /demo/dictate is open to any verified customer, so it costs CPU (one request
at a time).

RECOMMENDED_NEXT_ACTION: REV reviews; on pass, commit, push, deploy.

HUMAN_APPROVAL_REQUIRED: none beyond the recorded one.

STATUS: READY_FOR_REVIEW
