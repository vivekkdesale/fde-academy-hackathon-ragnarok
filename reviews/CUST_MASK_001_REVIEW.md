# CUST-MASK-001 review (REV)

**Outcome: PASS_WITH_OBSERVATIONS.** The typed mobile number no longer stays readable in the chat. No defect in the change.

Reviewed: `git diff HEAD -- app/static/lanesure.html` against `46a835e`; file of 15:21:18 (19 Dec). Approval: `APPROVALS.md`, 15:36, "deploy" after review.

## Checked
- Only the chat bubble changes (`lanesure.html:648-649`). The value sent to `/demo/customer/verify` is still `text`.
- Run of the same rule: spaced, `+91`, bracketed, dotted and in-a-sentence numbers all show as `••••••7481`. Car numbers, including the BH form, stay as typed; no plate in `data/` has more than six digits.
- The bubble is written with `textContent`, so nothing typed is run as HTML. Voice is not available before verification, so dictation cannot bypass the mask at sign-in.

## Observations
| ID | Severity | Observation |
|---|---|---|
| M1 | LOW | The rest of CUST-SIMPLE-001 O2 remains: closing the helpdesk does not sign out, so the next person at the same browser still sees the Customer ID and claims for up to 8 hours. The handover lists this |
| M2 | INFORMATIONAL | Not masked: a number of six digits or fewer, one typed in words or in non-Latin digits (neither would sign in), and anything typed after verification |

O1, O3 and O4 from the CUST-SIMPLE-001 review are not part of this change.

## Tests (my runs)
- `tests/`: PASS, 265. `evaluations/b4`: PASS, 33.
- Browser behaviour: NOT_EXECUTED by me; the handover reports a headless run. Official scorer: NOT_EXECUTED (`/ask` is not in this diff).
