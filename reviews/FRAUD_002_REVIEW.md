# FRAUD-002 review (REV, round 1)

**Outcome: CHANGES_REQUIRED** (R1; the rest are LOW).

Reviewed: `git diff -- app` against `ad8991a` (`app/app.py`, `app/lookups.py`) and `tests/test_fraud_chat.py`, all of 16:48:15 (19 Dec). Approval: `APPROVALS.md`, 16:45, local only.

## Priority checks
- **Non-manager learns a flag:** none found, with English and Hinglish list wording, "suspicious", single claims and follow-ups.
- **Follow-up crossing users or conversations:** none. Another conversation, executive or customer on the same conversation id got no claim.
- **The four points:** removal and clearing are refused as read-only; "is it flagged?" keeps the claim; the new list wordings work; flag and status are answered together.

## Findings

| ID | Severity | Finding and evidence (run through `ask`) | Fix |
|---|---|---|---|
| R1 | MEDIUM, blocking | **Brings back FRAUD-001 G3, which was closed.** Any claim-numbered question saying "flagged" now counts as a fraud-flag question (`lookups.py:184-185`). A manager asking "Is claim CL-26-0001001 flagged for total loss?", "... for high use?" or "Which claims besides CL-26-0001001 are flagged?" gets "Fraud flag: no." with value `no`. An executive is now told only a claims manager can access "that field" for the total-loss question. Before this change these returned `not_found`. The existing test checks only `_flags`, not `route` | Count "flagged" without "fraud" only when every other word is a plain lookup word; test these three through `ask` |
| R2 | LOW | The command pattern refuses some requests that change nothing (`app.py:92-95`): "Please raise a complaint, I was accused of fraud", "Can you clear my doubt about the fraud rules?", "Please add the steps to report a fraud", "Kindly put in writing what counts as fraud", "Flag status of claim X for fraud?" | Require "flag" as the object for add, raise, put and clear; "fraud" alone is too wide |
| R3 | LOW | Some change commands are not recognised: "Flag claim X", "Please flag claim X", "Take the flag off claim X" return `not_found`; "Fraud flag remove karo X" answers "Fraud flag: no." Nothing is changed in any case | Add these forms |
| R4 | LOW | After a list answer, "is it flagged?" refers to the last single claim asked about before the list. The reply names that claim | Clear the remembered claim after a list |

## Not in scope, noted
"Payable amount and fraud flag of claim X" returns only the amount, for every role.

## Tests (my runs, `DESK_MODE=scorer`, `HF_HOME=.venv/hf`, `HF_HUB_OFFLINE=1`)
- `tests/`: PASS, 308. `evaluations/b4`: PASS, 33.
- Official scorer on a temporary local server: 107/110; only E7a fails.
- The PM's 53-check role script, public mode and browser: NOT_EXECUTED by me.

---

## Round 2 outcome

**PASS_WITH_OBSERVATIONS.** R1 to R4 are fixed; I found no new defect.

Reviewed `app/app.py`, `app/lookups.py` and `tests/test_fraud_chat.py` of 16:51:25 (19 Dec).

| ID | Result | Evidence (my run through `ask`) |
|---|---|---|
| R1 | CLOSED | "flagged for total loss", "flagged for high use" and "claims besides X" return `not_found` for manager and executive; flag and status together still answer |
| R2 | CLOSED | My five round 1 examples are no longer refused as read-only |
| R3 | CLOSED | "Flag claim X", "Please flag claim X", "take the flag off", "flag remove karo", "flag hata do" and "unflag" are refused for manager and customer |
| R4 | CLOSED | After a flagged list or a settled count, "is it flagged?" no longer borrows the earlier claim; after a single-claim payable follow-up it still works |

No non-manager learned a flag, and no other role or conversation received the remembered claim.

Observations, none blocking:
- "Payable amount and fraud flag of claim X" returns only the amount (round 1, outside scope, listed in the handover).
- "Please show the flagged claims and clear fraud cases" now answers "Which claim do you mean?". Nothing is changed or disclosed.

Tests (my runs, `DESK_MODE=scorer`, `HF_HOME=.venv/hf`, `HF_HUB_OFFLINE=1`): `tests/` PASS, 332; `evaluations/b4` PASS, 33; official scorer on a temporary local server 107/110 (only E7a). Role script, public mode and browser: NOT_EXECUTED by me. No push or deploy is approved for this change.
