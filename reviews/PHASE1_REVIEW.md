# Phase 1 independent review (REV)

**Outcome: CHANGES_REQUIRED** (narrow: one urgent human check and a few matrix fixes; the business documents are usable as hypotheses).

Document review only; nothing was run and no web page was opened. `architecture/FEASIBILITY.md` was not present. Not checked: the private briefing notes, `PRIMER.md`, so claims resting on them are unverified.

**Checked and correct:** the ROI, sensitivity, payback and break-even arithmetic in the business case; external figures match the research notes, with their labels; 114 points and 110 scripted points.

## CRITICAL
None.

## HIGH
1. **Submission link not confirmed** (REQUIREMENTS_MATRIX RQ14). The kit requires the public repo by midnight and the link sent by the WhatsApp form (START_HERE step 2). The matrix says "form NOT CONFIRMED", and midnight has passed. An entry may be lost regardless of score. Fix: the human confirms the form was sent (or sends it now) and opens the repo link in a private window. "Pushed 23:50" was not verified by me.

## MEDIUM
2. **Acceptance criteria weaker than the brief** (SCENARIO_MATRIX E10, E6a). Both are † scenarios, so one `sources` entry must name the file and the deciding clause or section. E10 asks for the file only, because the scorer does. Fix: require the SOP section for E10 and the table or clause for E6a; check E2a and E9a the same way.
3. **Requirements missing from the matrix:**
   - SCORECARD must be produced against the **live** `/ask` URL (START_HERE step 5).
   - README must carry the live URL, video link, run command and the tools and libraries used (step 5, rule 1). RQ24 treats the list as a bonus.
   - `TEAM.md` if a team of two.
   - `value` formats (dates, times, rates, periods, roles) and `refused` for anything outside the desk's job or a planted instruction (API.md).
   - Cloud account sign-up and the deploy approval, both needed before RQ15.
4. **ROI leaves out large effects** (BUSINESS_CASE, ROI). It assumes full use on every claim from day one, with no ramp-up, pilot cost or discounting. Leakage avoided drives the result and has no evidence; the assistant approves nothing, so any saving depends on people acting on it. Fix: add an adoption factor and pilot cost, and lead with the Low and no-leakage cases.
5. **Sources unopened** (RESEARCH_NOTES). Every external item is a search summary; several are vendor or anecdote. Open the IRDAI circulars and GI Council page before the 10-11 AM presentation, or say on the slide that they are unverified.
6. **Data coverage is partial** (DATA_DISCOVERY §0; SCENARIO_MATRIX "Cannot be fully mapped"). Manual, field note, chat, letter, fax, WAV and parts of v3/v5 were unread or only partly seen, and no calculation input is confirmed. Do not treat the matrix's "Expected behaviour" as verified rules.

## LOW
7. COMMERCIAL_OPPORTUNITY "Insurer in-house AI (Liberty General, Reliance General)": the notes do not say either built in-house (the Reliance item names Microsoft Azure). Say "insurers already using AI". "Vendor and company pages (RN 5-7)" also includes press.
8. RQ22 classes D9 as bonus, but it is one of the 45 scenarios (RQ4, mandatory) and 4 points.
9. DATA_DISCOVERY §8 calls "Why was I paid less?" the commonest grievance text, but §0 says no counts were run. Give the count or drop "commonest".
10. Dispute measure is per 100 claims in INDUSTRY_RESEARCH §9 and per 1,000 in COMMERCIAL_OPPORTUNITY.

## INFORMATIONAL
- **Feasibility:** as of these documents nothing is built, the 9 AM deadline covers 53 questions, measured recall, deployment, screenshots and a video. The matrix sets no priority or cut-off; agree one (ARCHITECTURE §9 proposes a freeze).
- SCENARIO_MATRIX copies expected values from the key. It says they are for testing only; no code may hard-code them (START_HERE, "How the winners are picked").
- The pilot, buyer and SaaS price points are consistently marked as assumptions.

---

# RE-REVIEW (REV, round 1)

**Outcome: CHANGES_REQUIRED.** 7 findings CLOSED, 2 PARTIAL, 1 OPEN. The open one is HIGH and only the human can close it.
**G0:** Phase 1 **can be put to the human for a G0 decision**, provided finding 1 and the exceptions below are stated with it. It is not "all findings closed", and REV gives no approval. APPROVALS.md (01:08) records G0 as pending.

Read tool only; nothing run; no web page opened. Criteria are unchanged.

## Original findings

| ID, severity | Issue | Corrective action asked | Evidence I checked | Status and justification |
|---|---|---|---|---|
| 1 HIGH | Submission form not confirmed | Human confirms or sends it; checks the repo link | REQUIREMENTS_MATRIX RQ14 ("form NOT CONFIRMED"); CLOSURE_REGISTER T13 (BLOCKED) | **OPEN.** No receipt or human statement. Repo being public is the PM's report; I did not check it |
| 2 MEDIUM | † criteria weaker than brief | Require file plus location (E10, E6a; check E2a, E9a) | SCENARIO_MATRIX rows E2, E6, E9, E10 and Unresolved 6 | **CLOSED.** All four now require a location |
| 3 MEDIUM | Requirements missing | Add them | REQUIREMENTS_MATRIX RQ26-RQ30 | **CLOSED.** Live scorecard, README contents, TEAM.md, value/refused, deploy approval all present |
| 4 MEDIUM | ROI omits adoption, ramp, pilot | Add them; lead with Low and no-leakage | GTM ROI tables; BUSINESS_CASE ROI; recomputation below | **CLOSED.** Added, and the negative result leads. Still undiscounted (disclosed; Base is negative even so) |
| 5 MEDIUM | External sources unopened | Open them before presenting, or label unverified | SOURCE_VERIFICATION and addendum; INDUSTRY_RESEARCH; GTM | **PARTIAL.** Failed pages removed and labels added. That the IRDAI and GI Council texts were opened rests on the PM's record; a person should open both before presenting |
| 6 MEDIUM | Data coverage partial | Do not treat expected behaviour as verified | DATA_DISCOVERY §0, §5.1, §9; SCENARIO_MATRIX Check column | **PARTIAL.** Much better and honestly marked. WAV (E5) and SIU (E7) unread, garage audit damaged, not all bulletins read |
| 7 LOW | "In-house AI" unsupported | Say insurers use AI | GTM Alternatives | **CLOSED** |
| 8 LOW | D9 classed as bonus | Reclassify | RQ22; SCENARIO_MATRIX D9 section | **CLOSED** |
| 9 LOW | "Commonest grievance" uncounted | Count or drop | `csv/grievances.csv`, all 90 rows | **CLOSED.** 76 / 8 / 6 confirmed |
| 10 LOW | Per 100 vs per 1,000 | Use one unit | GTM Problems; INDUSTRY_RESEARCH §9 | **CLOSED.** Both per 100 |

## GTM ROI recomputation
Matches: potential 5.2 / 12.5 / 27.5 / 110; years 2-3 realised 1.0 / 2.3 / 11.3 / 72; year-1 net -33.6 / -23.9 / -19.4 / 30.4; three-year net -47.6 / -31.4 / -8.9 / 164.4; all-potential row; every sensitivity pair; Base payback about 4.7 years; break-even about 13,200 claims or 0.70% leakage. BUSINESS_CASE agrees. The inputs remain assumptions with no evidence.

## Spot checks
- **Circular 2026/44:** page image says ₹1,00,000; text layer says ₹1,60,000. DATA_DISCOVERY and CR-001 item 5 are right.
- **Rulings:** Circular 43, wording v4 F3 and Manual 2.1, 2.2, 4.2, 4.6, 4.7 read as quoted. The F3 (₹50,000) against Circular 43 (₹60,000) conflict is real. Circulars 33, 36, 41 not opened by me.
- **Amounts (my arithmetic on `scenario_claims.txt`):** B4 35,970; B5 12,800; B6 2,74,000; B7 31,210; D5 31,590; E1 1,09,200 all reproduce. v4 schedules opened; v3 rates taken from DATA_DISCOVERY; B5/B7 claim-count history not checked.
- **Other rows:** E9, F1, F2, F5, F8 rules match the Manual text.

## New issues
| ID, severity | Issue and evidence | Action |
|---|---|---|
| N1 HIGH (build, not G0) | Approved ARCHITECTURE §2 runs OCR only when a page has no text, so it would read ₹1,60,000 and name the wrong approver in E1b. My ARCH-001 review missed this | Human decides CR-001 before scan ingestion is built |
| N2 MEDIUM | Photo limit still needs a human ruling (RULINGS §1); F7 depends on it | Human decides |
| N3 MEDIUM | DATA_DISCOVERY §5.1 reports conflicts the matrix omits: D8 and E1 cause is `flood_engine` but remarks describe a collision or impact (confirmed in `scenario_claims.txt`). B4's survey is dated 19 Dec (the matrix does note this) | Add to D8 and E1 rows; answers should state the disagreement |
| N4 LOW | Stale text: SCENARIO_MATRIX says claim rows unread (Unresolved 4, D8, E1) although DATA_DISCOVERY §5.1 read them; FEASIBILITY still says "partial pass" and "draft architecture" | Refresh |
| N5 LOW | RQ14 and T13 have no recorded contact with the organisers about a late or unconfirmed form | Human, with finding 1 |

---

# RE-REVIEW 2 (REV, round 2, last)

**Outcome: CHANGES_REQUIRED, escalated to the human** (AGENTS.md allows two rounds). The only unresolved HIGH from the original review, finding 1, needs a human action, not agent rework.
**G0:** unchanged. Phase 1 can be put to the human for a G0 decision with the open and partial items stated. This is not an approval.

Read tool only; nothing run.

## Final status
| ID | Severity | Final status | Basis |
|---|---|---|---|
| 1 | HIGH | **OPEN** | REQUIREMENTS_MATRIX RQ14 still "form NOT CONFIRMED"; APPROVALS.md has no statement on it |
| 2, 3, 4 | MEDIUM | CLOSED | As in round 1 |
| 5 | MEDIUM | **PARTIAL** | No new evidence: a person should open the IRDAI and GI Council texts before presenting |
| 6 | MEDIUM | **PARTIAL** | DATA_DISCOVERY §3.4 and §9 now report all circulars and bulletins read; WAV (E5), SIU file (E7) and the damaged garage audit remain unread. Table counts in §2 match integrity.txt. I spot-checked, not re-read, the new §3.4 |
| 7, 8, 9, 10 | LOW | CLOSED | As in round 1 |
| N1 | HIGH (build) | **OPEN** | Human decision on CR-001, before scan ingestion |
| N2 | MEDIUM | **OPEN** | Human ruling on the photo limit (F7) |
| N3 | MEDIUM | CLOSED | SCENARIO_MATRIX D8 and E1 now state the cause/remarks disagreement |
| N4 | LOW | CLOSED | Matrix Unresolved 4 and FEASIBILITY header and §6 refreshed. Trivial: FEASIBILITY §6 says no payable was recalculated, while the matrix records hand recalculations by QA |
| N5 | LOW | **OPEN** | Goes with finding 1 |

The matrix's new "V" claims for B1, B2, D1, F8, B5 and B7 match `.venv/phase1_inputs/remaining_checks.txt` (the PM's query output; I did not run it).

## DE's two new items
| Item | Result | Evidence and note |
|---|---|---|
| CL-26-0003235 cashless at G-114 after suspension | **CONFIRMED** | `claims.csv` line 934: flood_body, Pune, loss 23 Nov, intimated 8 Dec, G-114, cashless, assessed. `bulletin_2026-11-16` suspends G-114 from 12 Nov. No reinstatement in the 14 Dec bulletin; for the other later bulletins I rely on DE §3.4. The answer on this claim should state the disagreement (LOW; D4 itself is unaffected) |
| 14 Dec bulletin says v5 is "being finalised" (A1) | **CONFIRMED, no ruling needed** | The bulletin says so. The v5 PDF is effective 15 December and its F1 says 48 hours. A bulletin only reports and the document is followed (Manual 1.9, 2.9). Cite v5 F1; the value is the same as v4 F1. DATA_DISCOVERY open question 2 can close |

---

# DEMO-UI-001 review (REV, G4 per APR-008)

**Outcome: PASS_WITH_OBSERVATIONS**, with one HIGH exposure that follows from the official API and needs the human to accept and disclose it. Read tool only: nothing run, so the approval's condition that score and access tests still pass is NOT_EXECUTED by me. Read: app.py, demo_ui.py, cxo_snapshot.py, lanesure.html, access.py, complex_docs.py, Dockerfile, deploy.sh, .dockerignore, .gitignore. Other route modules not read.

**Finding 1 (submission form) is now CLOSED:** APPROVALS.md, 08:01, human: "Form sent".

| ID | Severity | Finding and evidence | Fix |
|---|---|---|---|
| D1 | HIGH (by contract) | In public mode `POST /ask` believes the sent id and role (app.py:366-370; access.py:9-16). Anyone with the URL can send `ST-031` + `claims_manager` and get manager access (full contacts, fraud flags), or any customer ID. The demo passwords and customer verification therefore protect only the pages, not the data. The data is synthetic | API.md requires it, so no change for scoring. Human accepts; README and video must not present the login as data protection; take the service down after judging. Never use with real data |
| D2 | MEDIUM | deploy.sh:10-28 gives `exec1`, `manager1` and `cxo` the same password, so anyone handed the CXO or executive login also has the manager's | Separate passwords, or share none |
| D3 | LOW | Login throttle counts failures after the check, so parallel requests can exceed 5 (demo_ui.py:117-130, 181-188); the `fails` map is never pruned. Unknown login names are hashed twice (line 185), a timing hint | Count before checking; use a fixed dummy hash |
| D4 | LOW | Logout only deletes the cookie; a copied token stays valid 8 hours (demo_ui.py:132-135, 211-214) | Accept for the demo |
| D5 | LOW | Public `/ask` has no length or rate limit (app.py:72-75, 367) on a single instance (deploy.sh:36): a flood can stop it during judging | Cap question length |
| D6 | LOW | `/static/` needs no sign-in (app.py:34, 238). `app/static/cxo_snapshot.json`, if generated, would expose the stakeholder figures. It was not present when read | Do not generate it into `static/` |
| D7 | INFORMATIONAL | `/docs` and `/openapi.json` are public and list the `/demo` routes, with no CSP on `/docs`. Fonts load from Google; browser voice input may send audio to the browser vendor. The login page says "sample executive view" although it is live | Mention voice in README; fix the wording |

**Checked, no defect found**
- **Public mode:** only `/`, `/staff`, `/ask`, `/health`, `/docs`, `/openapi.json`, `/demo/*`, `/static/*`; `/login`, `/session`, `/dictate` are blocked (app.py:226-239). Same-origin check on `/demo` POSTs; SameSite strict, HttpOnly, Secure set by deploy.sh.
- **Demo access:** `/demo/ask` takes id and role from the signed session; customer claims filtered by owner; dashboard staff only, fraud flag manager only; summary stakeholder only and aggregate.
- **XSS:** every server string put into `innerHTML` passes `esc`; typed text uses `textContent`; the script is pinned by CSP hash.
- **Secrets:** none hard-coded in the files read. The session secret and hashes are made at deploy time; `.dockerignore` excludes dot-files (so `.env`) and the IT export that holds the SIU password, and the Dockerfile asserts the export is absent. The values are visible to anyone with access to the cloud project.
