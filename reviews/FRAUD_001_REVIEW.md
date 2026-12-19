# FRAUD-001 review (REV, round 1)

**Outcome: CHANGES_REQUIRED** (G1, G2: wrong flag counts).

Reviewed: `app/lookups.py`, `app/cxo_snapshot.py`, `app/static/lanesure.html`, `tests/test_fraud_flags.py` of 13:42:02 and `app/db.py` of 13:41:22 (19 Dec).

## Priority questions
- **Can a non-manager learn a fraud flag?** None found. Executive and customer flag questions are refused, not answered, or answered without the flag. Differential check: for an executive, six question forms on all 41 flagged claims against an unflagged claim of the same status gave identical replies apart from the claim number. The CXO dock declines. The public `/ask` role limit (DEMO-UI-001 D1) stands, and now lists all 41 numbers in one request, as the handover says.
- **Can a question get a wrong flag count?** Yes.

## Findings
Truth from `data/`: 41 flagged; 13 open, 25 settled, 3 rejected, 2 approved.

| ID | Severity | Finding and evidence (run through `ask`, as claims manager ST-031) | Fix |
|---|---|---|---|
| G1 | HIGH | Combined states drop one side (`lookups.py:101-111`). "open or settled" answers 25 (true 38); "open and closed" answers 13 (41); "closed or approved" answers 2 (30) | Take the union of every state named, or decline |
| G2 | HIGH | Declined flag questions fall into `_count` (`lookups.py:125`), which answers with all settled claims. "How many settled claims are not flagged for fraud?" answers 755 (true 730). "... are unflagged", "... have no fraud flag" and "claims flagged last month are settled" also answer 755 | `_count` returns nothing, or `_flags` declines, whenever the question mentions a flag |
| G3 | MEDIUM | The one-claim path has no word check (`lookups.py:83-91`). "Is claim CL-26-0001001 flagged for total loss?" and "... for high use?" answer "No, not flagged for fraud" with value `no`. "Which claims besides CL-26-0001001 are flagged?" answers about that one claim | Require "fraud", or only fraud-flag words, before answering yes or no |
| G4 | LOW | "What is the fraud flag and status of claim X?" and "... flagged and what is its status?" now return the flag only and drop the status (or payable amount). The exclusion at `lookups.py:75` catches only "status and" | Skip `_flags` when another field is asked, in either order |

Add G1 and G2 examples to `tests/test_fraud_flags.py`.

## Earlier items
F7 (non-Latin words): closed, by reading the new check in `cxo_snapshot.py`. F8 (voice recording): closed by code reading (`stopMics`); not tried in a browser.

## Tests (my runs, `DESK_MODE=scorer`)
- `tests/`: PASS, 215. `evaluations/b4`: PASS, 33.
- Official scorer on a temporary local server: **103/110**. E7a fails as before. **E5 also fails here** (recorded-call complaint): audio transcription returns empty text on this machine. It is not caused by this change (neither new handler acts on that question; `evidence.py` is unchanged), but the live record says 107/110. Before deploying, confirm E5 passes on the build being shipped.
- Browser behaviour: NOT_EXECUTED.

---

# Re-review, round 2 of 2 (REV)

**Outcome: PASS_WITH_OBSERVATIONS.** G1 to G3 are fixed; a LOW part of G4 remains. No non-manager learned a flag in my probes.

Reviewed `app/lookups.py` of 13:45:53 and `tests/test_fraud_flags.py` of 13:45:24 (19 Dec).

| ID | Result | Evidence (run through `ask`) |
|---|---|---|
| G1 | CLOSED | "open or settled", "open and closed", "closed or approved" now ask for one status. Single states match the data: open 13, settled 25, rejected 3, closed 28 |
| G2 | CLOSED | "not flagged", "unflagged", "no fraud flag", "flagged last month" no longer return 755. Ordinary settled (755) and waiting-for-manager (70) counts still work |
| G3 | CLOSED | "flagged for total loss", "flagged for high use" and "claims besides X" give no yes or no |
| G4 | PARTLY (LOW) | "fraud flag and status" now returns both. When the word "fraud" is absent ("Is claim CL-26-0001060 flagged and what is its status?"), only the status comes back and the flag part is silently dropped; "flagged, and what is the payable amount?" likewise returns only the amount. No wrong figure. `test_status_is_kept_when_asked_with_the_flag` checks only for "Status:" |

Optional fix for G4: treat "flagged" like "fraud" in the field path (`lookups.py`, `fraud = re.search(...)`), for managers only.

## Tests (my runs, `DESK_MODE=scorer`, `HF_HOME=.venv/hf`, `HF_HUB_OFFLINE=1`)
- `tests/`: PASS, 231. `evaluations/b4`: PASS, 33.
- Official scorer on a temporary local server: 107/110; only E7a fails. The E5 failure in round 1 was my missing `HF_HOME`, not a defect.
- Browser behaviour: NOT_EXECUTED.
