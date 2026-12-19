# UI-DOCK-001 review (REV)

**Outcome: CHANGES_REQUIRED** (two HIGH/MEDIUM problems below; both are small fixes).

Reviewed version: `app/cxo_snapshot.py` of 13:34:15, `app/static/lanesure.html` of 13:32:51, `app/demo_ui.py` of 13:31:34 (19 Dec). `cxo_snapshot.py`, the test and the diff changed while I was reviewing; everything about the answerer below was re-run on the 13:34 version.

## The two priority questions

**Can a CXO question get an individual claim or personal detail?** No, not through the dock. Every reply is built from counts, sums and file-type totals, user text is never echoed, and any word outside a fixed list is declined (`cxo_snapshot.py:139-149, 186`). `demo_ui.py:141-142` returns before `/ask` for stakeholders. This does not change the accepted public `/ask` exposure (DEMO-UI-001 D1).

**Can it get a wrong total?** Yes (F1).

**Can one account see another's chat?** Not from the server. In the same browser, yes (F2, F3).

## Findings

| ID | Severity | Finding and evidence | Fix |
|---|---|---|---|
| F1 | HIGH | Ordinary questions return the wrong figure. Run against `data/`: "How many claims are waiting for payment?" gives 1,150 (all claims; 60 are waiting). "How many payments are pending?" gives 755 (payments already made). "How many claims are resolved?" gives 1,150. Causes: the `waiting` pattern (`cxo_snapshot.py:217`) misses these phrasings, `payments` is tested before "pending" (220-221), and unmatched questions with "claims" fall to the total (253-255) | Cover "waiting for payment" and "payments ... pending"; decline "resolved" unless about grievances; add these three as tests |
| F2 | MEDIUM | A late answer lands in the next account's screen. `staffAsk` (`lanesure.html:727-734`) and the lookup buttons (716-726) write into `#thread` / `#lookupResult` after the wait without checking who is signed in; sign-out (678-682) only empties them. A manager who asks, signs out and hands over can have the answer appear for the next user, including the CXO "totals only" dock. The customer helpdesk does the same after "Start again" (623-626). By code reading; not reproduced in a browser | Note the conversation id before the wait and drop the reply if it changed; change it on sign-out |
| F3 | MEDIUM | Session expiry clears nothing (`showStaffLogin` from 684/695/723/732 paths), and `openAccount` (684-700) does not reset `#lookupResult`, `#claimId` or `#dashRows`. After a manager's session expires, an executive signing in on the same page can see the manager's lookup answer; sign-out also leaves the old table (with fraud column) until the reload returns. A customer re-verifying after expiry keeps the earlier thread (625, `custStart(true)`) | One clear-all function, called from `openAccount` and on every return to sign-in |
| F4 | MEDIUM | Some amounts and counts answer a different question. "How much have we paid on open claims?" returns the open-claim estimate ₹1,43,20,700 as the value; "What is the estimate on settled claims?" returns the same open-claim figure (`:231-233`). "How many claims are open or settled?" returns 755, silently dropping "open" (240-246). The sentence names what was counted, so it is noticeable | Decline these combinations, or include every term asked |
| F5 | LOW | "How many managers do we have?" returns 70 referred claims (`:243`) | Require "waiting" or "claims" with "manager" |
| F6 | LOW | At 390 px the top bar stops at about 232 px, leaving a blank block beside it (`exec1-390.png`) | Let `nav` stretch in the column layout |

## Checks
- `tests/`: PASS, 173 passed (my run). The handover says 190; the test file has changed since, and I only ran `tests/`.
- 2 rounds of adversarial questions against `answer()`; the first was on the superseded version and is not used above.
- Screenshots viewed: 4 of 18 (`manager1-1024`, `cxo-1280`, `customer-1280`, `exec1-390`). Nothing covered by the side dock in those.
- XSS: CXO replies go through the same escaped `answerEl`; no new unescaped insertion in the diff.
- Official scorer, browser behaviour: NOT_EXECUTED.

Besides reading, I used the shell to list screenshot names, check file times and git status, and run the answerer and tests without writing caches. No application file was changed.

---

# Re-review, round 2 of 2 (REV)

**Outcome: PASS_WITH_OBSERVATIONS.** F1 to F5 are fixed; two LOW items remain.

Reviewed: `app/cxo_snapshot.py` and `tests/test_cxo_agent.py` of 13:39:00, `app/static/lanesure.html` of 13:37:29, `app/demo_ui.py` of 13:31:34 (19 Dec). The answerer changed again at 13:39 during this round; it was re-read and re-run.

| ID | Result | Evidence (mine) |
|---|---|---|
| F1 | CLOSED | "waiting for payment" and "payments pending" give 60; "claims resolved" is declined |
| F2 | CLOSED (code reading) | `clearAll()` changes account and staff conversation ids; `staffAsk`, lookup, dashboard, executive view and customer chat drop replies for an older id |
| F3 | CLOSED (code reading) | `openAccount` and `showStaffLogin` both call `clearAll()`; the customer thread is always cleared on restart |
| F4 | CLOSED | Paid-on-open and estimate-on-settled are declined; "open or settled" reports 324 and 755 |
| F5 | CLOSED | "How many managers do we have?" is declined |
| F6 | CLOSED | Regenerated `exec1-390.png` (13:38:44) shows a full-width top bar |

No individual claim or person was returned by any probe.

## Remaining observations
| ID | Severity | Finding | Fix |
|---|---|---|---|
| F7 | LOW | Words not in Latin letters are dropped before the word check (`cxo_snapshot.py:213`), so "How many claims in ठाणे?" or "How many रद्द claims?" returns all 1,150. The sentence says "claims in all" | Decline when the question has non-ASCII letters |
| F8 | LOW | `clearAll()` does not stop a voice recording in progress (`wireMic`), so words dictated across a sign-out could be sent under the next sign-in. By code reading; not reproduced | Abort recognition in `clearAll()` |

## Tests
- `tests/`: PASS, 196 passed.
- `evaluations/b4` with `DESK_MODE=scorer`: PASS, 33 passed (run before the 13:39 change; that folder does not use the answerer).
- A plain `pytest` from the project root does **not** pass: 30 failed, 195 passed. `evaluations/b4` gets HTTP 403 without scorer mode, and some `tests/` cases fail when both folders share a run. Run the folders separately and state the mode with any total.
- Official scorer and browser behaviour: NOT_EXECUTED.
