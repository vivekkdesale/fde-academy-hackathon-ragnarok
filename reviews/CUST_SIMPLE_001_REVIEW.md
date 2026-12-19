# CUST-SIMPLE-001 review (REV)

**Outcome: PASS_WITH_OBSERVATIONS.** I found no way to sign in, or learn anything, with a wrong or partial detail. The observations are LOW.

Reviewed: the diff against `4889dcc` for `app/demo_ui.py`, `app/static/lanesure.html`, `tests/`, `DECISIONS.md` and the demo sign-in sentence in `README.md`; files of 15:00:15 (19 Dec). `app/dictation.py` was not reviewed, as the handover asks.

## The three questions

**Wrong or partial detail:** refused. Wrong last digit, nine digits, partial plate, a `%` wildcard and an unknown plate all got the same 401 message and no cookie. The plate must match exactly after removing spaces and hyphens, the query is parameterised, and more or less than one matching customer is refused (`demo_ui.py:241-250`). In `data/` no plate belongs to two customers, no stored phone has under ten digits, and no plate fails the page's format check.

**Lockout:** five wrong tries in turn lock the address, the right details then get 429, and a forged `X-Forwarded-For` first entry does not help when `K_SERVICE` is set. Parallel requests get past it (O1).

**Left on screen:** "Start again" and an expired session clear the chat, the box, speech and the recording. See O2 to O4.

## Observations

| ID | Severity | Finding | Fix, optional |
|---|---|---|---|
| O1 | LOW | A parallel burst gets about **40 guesses, not 5**, before the lock: 200 simultaneous wrong tries gave 40 × 401 and 160 × 429. The count is added only after the check (`demo_ui.py:157-170, 237-249`). Too few to guess a ten-digit number, but the stated limit is not the real one. This predates the change (DEMO-UI-001 D3) and matters more with two details | Record the attempt inside `throttle`, before checking, and remove it on success |
| O2 | LOW | The chat keeps the typed registration and **mobile number** after sign-in, which together are the whole sign-in. Closing the helpdesk does not clear it or sign out, and the session lasts 8 hours, so the next person at the same browser sees both, the Customer ID and the claims. By code reading | Show the number as `••••••7481` in the chat bubble; consider signing out on close |
| O3 | LOW | "Start again" pressed while the check is still running can leave a signed-in cookie: the screen is cleared and the reply ignored, but the server may set the cookie after the logout, so a reload restores that customer. Narrow timing; by code reading | When the reply is for an old conversation, call `/demo/logout` again |
| O4 | LOW | A failed check for an old conversation still writes its error into the new chat and resets the step (`lanesure.html`, the `catch` in `custInput`). No personal data | Return if `conv !== cust.conv` there too |

## Notes
- Extra digits in front of a correct number are accepted (only the last ten are compared). All ten correct digits are still needed.
- The weaker sign-in (two details that others may know, no one-time code) is recorded in `DECISIONS.md` as the owner's choice. The public `/ask` exposure (DEMO-UI-001 D1) is unchanged.
- The README sentence matches the data: `TS09HY6441` with `01048 97481` belongs to `CU-10046`.

## Tests (my runs)
- `tests/`: PASS, 265. `evaluations/b4`: PASS, 33.
- Lockout and wrong-detail probes on a temporary loopback server.
- Browser behaviour and official scorer: NOT_EXECUTED (`/ask` is not in this diff).
