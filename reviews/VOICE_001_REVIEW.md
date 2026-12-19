# VOICE-001 review (REV)

**Outcome: CHANGES_REQUIRED** (V1 and V2).

Reviewed: the voice diff against `5a331ef`; `app/dictation.py` and `tests/test_voice.py` of 14:20:50, `app/demo_ui.py`, `app/static/lanesure.html`, `README.md`, `DECISIONS.md` of 14:05:19 (19 Dec). The "Who it is for" table and diagram edits in `README.md` were not reviewed.

## Findings

| ID | Severity | Finding and evidence | Fix |
|---|---|---|---|
| V1 | HIGH | **Wrong claim numbers are made up from ordinary words.** When only eight digits are heard, a following "one", "oh" or numeral becomes the ninth (`dictation.py:26`). "CL 26 001534 one more thing" becomes `CL-26-0015341 more thing`; "CL 26 001534 oh and what is payable" becomes `CL-26-0015340 and ...`; "CL 26 001534, 2 days late" becomes `CL-26-0015342 days late`. A tenth *spoken* digit is also cut off: "... one five three four five" becomes `CL-26-0001534 five`, because the lookahead only checks numerals. This breaks "no missing digit is filled in". The check-before-send step lowers the harm, but the result looks like a real claim number | Do not convert when number words and numerals are mixed at the end, or when a digit word follows the ninth digit. Add these sentences to `test_voice.py` |
| V2 | MEDIUM | **Dictated text stays for the next customer.** `custStart()` clears the thread but not `#custQ` (`lanesure.html`, `custStart`, about line 637). Voice now leaves text in the box instead of sending it, so after "Start again" or an expired session the next person sees it, possibly with a claim number. By code reading | `$('custQ').value = ''` in `custStart()` |
| V3 | LOW | Closing the helpdesk (× or Escape, `closeHelp`, line 704) does not stop a recording; the mic stays on for up to 15 seconds and the text still arrives | Call the `stopMics` functions in `closeHelp` |
| V4 | LOW | "Start again" does not cancel speech already being read, and "Read answers aloud" stays ticked for the next sign-in (the mic ticks it) | Cancel speech in `custStart`; untick in `clearAll` and `custStart` |
| V5 | LOW | `/demo/dictate` reads and parses the whole body before the session check, with no rate limit and one shared lock. The README publishes a demo customer's details, so anyone can keep voice busy for others (429). Typing still works | Check `content-length` first, as `/dictate` does (`app.py:335`); accept for the demo otherwise |

## Checked, no defect found
- A session is required (401 without); the customer mic refuses before verification; public-mode POSTs keep the same-origin and JSON checks.
- Audio is held in memory, not logged or saved. No `SpeechRecognition` remains in the pages. Read-aloud picks only `localService` voices and stays silent without one.
- A recording or reply started under one sign-in is dropped after sign-out, account switch or "Start again" (`account` and `cust.conv` checks).
- Transcribed text is placed with `input.value` and messages go through `noteEl` escaping. It is not sent on its own.

## Tests (my runs)
- `tests/`: PASS, 245, including the local-model test (`HF_HOME=.venv/hf`). `evaluations/b4`: PASS, 33.
- Real microphone, browser behaviour, dictation inside the container, official scorer: NOT_EXECUTED. `/ask` code is not in this diff. After deploying, try one dictation on the live site.

---

## Round 2 (REV, last round)

**Outcome: PASS_WITH_OBSERVATIONS.** V1 to V4 are fixed, and V5 except the rate limit. Two LOW edge cases remain.

Reviewed: `app/dictation.py` and `tests/test_voice.py` of 14:32:52, `app/demo_ui.py` and `app/static/lanesure.html` of 14:31:01 (19 Dec). `README.md` and `DECISIONS.md` were not re-reviewed.

| ID | Result | Evidence |
|---|---|---|
| V1 | CLOSED for the reported cases | All four round 1 sentences now stay as heard (my run); nine spoken words convert only at the end of a phrase. See V6 |
| V2 | CLOSED (code reading) | `custStart` and `clearAll` empty `#custQ` |
| V3 | CLOSED (code reading) | `closeHelp` stops recordings and speech. See V7 |
| V4 | CLOSED (code reading) | Speech cancelled and boxes unticked on restart and sign-in change |
| V5 | CLOSED in part, rest accepted as LOW | Session, then `content-length`, are checked before the body is read; 401, 413 and 400 are tested. Still no rate limit and one shared lock |

| ID | Severity | Remaining observation | Fix, optional |
|---|---|---|---|
| V6 | LOW | With numerals, three digits followed by any four-digit number still join: "CL 26 001 2026" becomes `CL-26-0012026`, "CL 26 000 1500 rupees" becomes `CL-26-0001500`. Needs the speaker to stop after three digits; the text is shown before sending | Require a space-free seven digits, or the 3-4 split only with a hyphen or at the end of a phrase |
| V7 | LOW | If the helpdesk is closed while the browser is still asking for microphone permission, recording starts after the answer, with the widget hidden (`wireMic`: `stale()` does not see a close). By code reading | Have the stop functions mark a pending start as cancelled |

Tests (my runs): `tests/` PASS, 254; `evaluations/b4` PASS, 33. The Playwright re-run is the PM's report; I did not run a browser, the container or the official scorer (NOT_EXECUTED). After deploying, try one dictation on the live site.
