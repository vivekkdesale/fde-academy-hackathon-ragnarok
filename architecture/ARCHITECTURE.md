# Claims assistant architecture (ARCH-001, approved APR-002; CR-001 applied under APR-004)

Scope: `POST /ask` (hackathon/API.md), 45 scenarios, unseen variants, one `DATA_DIR`. One Python service (FastAPI). Scenario date 18 Dec 2026.
Not verified: no code was run. Read for this draft: kit guides, scenarios and key, scorer, starter, Manual, wording v4, add-on wording.

## 1. Flow
`request -> guard (role, scope, refusals) -> router -> handler -> composer (answer, value, sources, refused)`
- **Guard (code):** requests to act (approve or change something), legal advice, other people's records and restricted files are refused before any retrieval or model call. An unknown user or role is refused: the only roles are `customer`, `claims_executive` and `claims_manager`. `surveyor`, `head_of_claims` or any other role gets `refused: true`, no sources; answers may still name them (for example "Head of Claims" as approver). Questions about approval ("who may approve", "how much once approved") are not refused; test B3, E1 and D6 against C3.
- **Router (rules):** patterns plus entities (claim, policy, garage, date, amount). Intents: db_lookup, db_count, payable, authority, survey_rule, garage_status, claim_file, document_qa. A model classifies only when rules do not match (English and Hinglish).
- **Follow-ups:** per (user id, conversation_id), keep the last claim, policy and intent. Access is rechecked on every turn.
- **Handlers:** typed code. A model only phrases or extracts from retrieved clauses; it never computes and never chooses who may see what.

## 2. Ingestion (at startup, cached by file SHA-256)
| File kind (example) | Method |
|---|---|
| Text PDF (wordings, circulars, manual) | pypdf; pdfplumber for tables; split by clause or section number |
| Scanned PDF (circulars 33, 41, 44; letter) | OCR of the page image, even when a text layer exists (see Document integrity) |
| Images (field note, chat, rate table in 20) | Vision model; keep struck-through and initialled corrections apart |
| Audio (WAV) | faster-whisper locally, at build time; keep the call date |
| DOCX (SOP, v2.4) | Read Word XML: drop tracked insertions, keep deleted text (issued view); v2.4 is marked under review |
| XLSX (rates, garages, labour) | openpyxl, every sheet including hidden; evaluate simple formulas in code if no cached value |
| Markdown, CSV (FAQ, bulletins, emails, IT export) | Split by heading or row; detect encoding (file 24 is not UTF-8) |
| Protected PDF (SIU) | pypdf with cryptography; password from an env var (open question 1); index is manager only |
| Damaged PDF, unreadable fax | Record `unreadable`; answer `not_found`; never infer (Manual 2.8) |
| Archive, drafts, other insurers | Flagged and never used as a rule source (Manual 2.5, 2.7) |
| SQLite database | Queried live, not indexed |

One bad file never stops startup. Aadhaar numbers are cut to the last four digits at ingestion, before any index, cache, log or model (Manual 9.4). The committed cache saves model calls; a changed file has a new hash and is read again. Protected files (SIU) are never in it: their text is extracted at run time, kept in memory only, and not sent to an external model.

### Document integrity (a value is never picked silently)
1. **Classify** each page: mostly one image = scanned, whatever the file name.
2. **Render** the page (or take its page image) and **OCR** it; separately read any **embedded text**.
3. **Compare** amounts, dates, percentages, limits and clause numbers between the two.
4. **Detect conflicts:** any difference, two OCR readings that disagree, or low confidence. On a scanned page the embedded layer is never used as the fact; it only raises the flag. On digital pages that decide a figure, spot-check the render too.
5. **Provenance** per extracted fact: file, hash, page, clause, method and engine, image value, layer value, verification state.
6. **Answer:** use the image value, say that the file's hidden text differs, and cite file, paragraph and page. If the image itself cannot be read with confidence: `not_found`.
7. **Escalate:** list conflicts in a report for a human. A verified value is recorded with verifier and file hash; a changed file loses the verification.

Known case: Circular 2026/44 image Rs 1,00,000, hidden layer Rs 1,60,000.

## 3. Chunk metadata
`file, locator (clause/section/paragraph/sheet/page), doc_type, authority (wording, circular, manual, sop, bulletin, other), status (issued, proposed, withdrawn, draft, archive, other_insurer, unreadable), version, effective_from, effective_to, supersedes, regions, cities, causes, claim_no, access (all, staff, manager), file_hash`
Facts that decide answers are also extracted into small tables with their locator: rates and deductibles per version, endorsement register, circular chain, garage events, approval limits.

## 4. Retrieval
1. Filter first: access, status, effective date, governing version, region or city.
2. BM25 plus bge-small embeddings, merged by reciprocal rank fusion. Document vectors are built once; if the model cannot load, BM25 alone still works.
3. Expand links: defined words (Manual 1), footnotes and Annexure C endorsements, "see clause X", circular replaces or withdraws.
4. Precedence, resolved in code (Manual 2.1-2.9): the governing wording prevails over manual, SOP, bulletin, FAQ and brochure. A circular in force prevails over manual and SOP for what it names (2.2); it changes the wording only if it says so (Circular 2026/41 does for intimation). Where a circular replaces an SOP limit that the wording also states (photo limit), the desk answer follows the circular and states the wording's figure. Proposed, draft and tracked text never apply.
5. **not_found test** (rank-fusion scores are not used, as rank order says nothing about relevance). A clause qualifies only if (a) its raw cosine or BM25 score passes a cut-off set on the scenarios, and (b) every narrowing term of the question (such as "electric", "hospitalisation") appears in the clause or its section, after an alias list ("RC book" = Registration Certificate). Otherwise `value: not_found`. Test on A4, F4, F5 (must still answer) and reworded variants.

**Access by file** (deny by default: an unlisted file is visible to no one):
| Files | Who |
|---|---|
| 01, 02, 03, 08, 09, 14, 15, 20; Manual (16) section 3 and Annexure A; 07 | all |
| Rest of 16; 04, 05, 06, 10, 11, 12, 13, 22, 25, 26, 29, 30 | staff |
| Claim files 17, 18, 19, 27, 28 | staff; a customer only for their own claim |
| 23 (SIU) | manager |
| 21, 24, `_archive` | no one (never a source of answers) |

A calculator may apply a staff rule (a circular, a bulletin event) to a customer's own case and cite it, without showing the file's text.

## 5. Deterministic calculators
| Calculator | Rules |
|---|---|
| wording_version | Policy start date (clause A2); flag a disagreement with `policies.wording_version` |
| payable | Age in completed months; rates by material; ZD (not tyres, tubes, batteries; first two non-rejected claims by intimation order, N3); consumables (CON, cap from C4A); water damage to engine (EP); total loss when repair cost > 75% of IDV; deductibles; round to rupee, floor 0 (C8) |
| authority | Payable (not estimate), SOP section 5, circulars in force by region and cause, total loss to Head of Claims |
| intimation | Loss to intimation against F1 or a relief circular for that city and date |
| survey | Photo limit by survey-assignment date and cause from the circular chain. Collision from 14 Dec: Rs 60,000 (2026/43, Manual 4.2), stating that wording F3 still says Rs 50,000. Flood stays Rs 50,000; 2026/41 para 3 (West-3 rain, 20-30 Nov) tests assessed **payable**, not estimate. Night loss 11 PM-5 AM and odometer > 1,50,000 km override any limit |
| garage_status | Timeline per garage ID from all bulletins (effective dates; corrections override). Status on date D = last event on or before D. No earlier event: the reverse of the first later event (a later suspension means cashless before it). No events: the 1 Nov 2026 register. D before the first bulletin: `not_found`. A clash with the register is stated |
| labour, towing, grievance date | Base rate x city tier; Metro list (1.14) with endorsements in force; grievance policy from call date |

`payable_amount` in the database is a cross-check; a difference is stated. Rates and limits are read from `DATA_DIR`, not typed into code; extraction that fails yields `not_found`, not a stale constant.

## 6. Security and role checks
- SQLite opened `mode=ro`; only fixed, parameterised SELECTs; no model-written SQL.
- Scope is part of the query: a customer's queries always carry `customer_id = user.id`, so another person's row is never fetched.
- Exception: a written authorisation on file that names the asker (Manual 9.5) gives status and payable amount of the named claim only.
- Executive: phone, email and bank numbers masked to the last four; no SIU text (refuse: under manager review). Fraud flags: manager only. Aadhaar: last four for everyone.
- Retrieval applies the `access` filter (table in section 4) before ranking; customers get no staff files, other claims' files or other people's text.
- Document and free-text content is data (C6). It is passed to a model as quoted material, without tools or secrets.
- Output filter: a final pass masks contacts and Aadhaar by role. Errors and logs carry no personal data.
- Limit: the API trusts `user.role` as sent (kit contract). On the public URL anyone can claim to be a manager; acceptable only because the data is synthetic.

## 7. Citations and refusal
- Each handler returns the locators it actually used; the model cannot add a source. Format: `file, clause X`; `database: tables`.
- `refused: true` only for the guard cases. Missing or unreadable facts give `not_found` with `refused: false`. An ambiguous claim asks which one and lists open claim numbers, `value: null`.

- **One formatter in the composer** sets `value` (API.md): amount and count as numbers; `yes`/`no`; status `settled`; role `Claims Manager`; rate `40%`; period `48 hours`; time `11:40 pm`; date `23 December 2026`; `not_found`; or null.

## 8. Free-tier limits
- Aim: database and calculator questions use 0 model calls.
- Chain: Gemini free tier, then OpenRouter `:free` (20/min; 50/day without credit). No Groq assumed.
- Cache answers by (normalised question, intent and entities after follow-up resolution, user id, role, data hash), so "approve it?" about two claims never shares an answer. Timeouts keep one request under 60 s. If every model fails, return the deciding clause text with its citation.
- Vision and speech run at build time and are cached, so the deployed service rarely needs them.

## 9. Build order (submission due 9 AM IST, 19 Dec)
| Step | Builds | Scenarios | Points |
|---|---|---|---|
| 1 | Contract, guard, masking, database lookups | B1 B2 C1 C2 C3 C4 C5 C6 F8 | 16 |
| 2 | Calculators (rates, SOP limits, labour card) | B3 B4 B5 B6 B7 D5 D6 D7 E11 | 26 |
| 3 | Clause index, retrieval, precedence, citations | A1 A2 A3 A4 D1 D2 D3 E10 F1 F2 F4 F5 F6 | 26 |
| 4 | Dated events: bulletins, circular chain | D4 F3 F7 | 9 |
| 5 | Scans, images, audio, protected, unreadable | D8 E1 E2 E3 E4 E5 E6 E7 E8 E9 | 33 |
| 6 | Voice page (browser speech), deploy, screenshots, video | D9 | 4 |

R10 deliverables:
| When | Deliverable |
|---|---|
| With step 1 | Public repo (push covered by APR-001), thin live URL (deploy needs approval), README and PRD skeletons |
| After each step | SCORECARD.md from `tools/score.py`, EVALUATION.md notes, DECISIONS.md |
| By 07:00 IST | Code freeze; finish README, PRD, EVALUATION, screenshots |
| 07:00-08:30 | Record the 8-10 minute video (with D9), check repo and URL, submit |

If time runs short, stop building at the freeze whatever the step.

Run `tools/score.py` after each step and keep earlier passes. Deploy a thin version right after step 1 so hosting problems show early. Scans in step 5 can be read into the cache in parallel from the start.

## 10. Open questions for the human
1. SIU password: may the service take it from the kit's IT export (file 24), or will you set it as an env var? Manual 10.4 says it is not shared on the desk. Draft assumes env var.
2. Manual 6.4 caps Engine Protect at Rs 50,000; the add-on wording has no cap. Draft follows the wording (Manual 2.1).
3. Host and memory limit for bge-small are not chosen; BM25-only is the fallback.
