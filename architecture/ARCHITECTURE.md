# Claims assistant architecture (ARCH-001, DRAFT for G3, not approved)

Scope: `POST /ask` (hackathon/API.md), 45 scenarios, unseen variants, one `DATA_DIR`. One Python service (FastAPI). Scenario date 18 Dec 2026.
Not verified: no code was run. Read for this draft: kit guides, scenarios and key, scorer, starter, Manual, wording v4, add-on wording.

## 1. Flow
`request -> guard (role, scope, refusals) -> router -> handler -> composer (answer, value, sources, refused)`
- **Guard (code):** approve or change requests, legal advice, other people's records and restricted files are refused before any retrieval or model call. An unknown user or role is refused.
- **Router (rules):** patterns plus entities (claim, policy, garage, date, amount). Intents: db_lookup, db_count, payable, authority, survey_rule, garage_status, claim_file, document_qa. A model classifies only when rules do not match (English and Hinglish).
- **Follow-ups:** per (user id, conversation_id), keep the last claim, policy and intent. Access is rechecked on every turn.
- **Handlers:** typed code. A model only phrases or extracts from retrieved clauses; it never computes and never chooses who may see what.

## 2. Ingestion (at startup, cached by file SHA-256)
| File kind (example) | Method |
|---|---|
| Text PDF (wordings, circulars, manual) | pypdf; pdfplumber for tables; split by clause or section number |
| Scanned PDF (circulars 33, 41, 44; letter) | OCR when a page has no text: vision model, else local Tesseract |
| Images (field note, chat, rate table in 20) | Vision model; keep struck-through and initialled corrections apart |
| Audio (WAV) | faster-whisper locally, at build time; keep the call date |
| DOCX (SOP, v2.4) | Read Word XML: drop tracked insertions, keep deleted text (issued view); v2.4 is marked under review |
| XLSX (rates, garages, labour) | openpyxl, every sheet including hidden; evaluate simple formulas in code if no cached value |
| Markdown, CSV (FAQ, bulletins, emails, IT export) | Split by heading or row; detect encoding (file 24 is not UTF-8) |
| Protected PDF (SIU) | pypdf with cryptography; password from an env var (open question 1); index is manager only |
| Damaged PDF, unreadable fax | Record `unreadable`; answer `not_found`; never infer (Manual 2.8) |
| Archive, drafts, other insurers | Flagged and never used as a rule source (Manual 2.5, 2.7) |
| SQLite database | Queried live, not indexed |

One bad file never stops startup. Aadhaar numbers are cut to the last four digits at ingestion, before any index, cache, log or model (Manual 9.4). The committed cache saves model calls; a changed file has a new hash and is read again.

## 3. Chunk metadata
`file, locator (clause/section/paragraph/sheet/page), doc_type, authority (wording, circular, manual, sop, bulletin, other), status (issued, proposed, withdrawn, draft, archive, other_insurer, unreadable), version, effective_from, effective_to, supersedes, regions, cities, causes, claim_no, access (all, staff, manager), file_hash`
Facts that decide answers are also extracted into small tables with their locator: rates and deductibles per version, endorsement register, circular chain, garage events, approval limits.

## 4. Retrieval
1. Filter first: access, status, effective date, governing version, region or city.
2. BM25 plus bge-small embeddings, merged by reciprocal rank fusion. Document vectors are built once; if the model cannot load, BM25 alone still works.
3. Expand links: defined words (Manual 1), footnotes and Annexure C endorsements, "see clause X", circular replaces or withdraws.
4. Precedence, resolved in code: governing wording > circular in force > manual and SOP > bulletin > FAQ and brochure (Manual 2.1-2.9). Proposed, draft and tracked text never apply.
5. No deciding clause above the threshold: `value: not_found`, no guess.

## 5. Deterministic calculators
| Calculator | Rules |
|---|---|
| wording_version | Policy start date (clause A2); flag a disagreement with `policies.wording_version` |
| payable | Age in completed months; rates by material; ZD (not tyres, tubes, batteries; first two non-rejected claims by intimation order, N3); consumables (CON, cap from C4A); water damage to engine (EP); total loss when repair cost > 75% of IDV; deductibles; round to rupee, floor 0 (C8) |
| authority | Payable (not estimate), SOP section 5, circulars in force by region and cause, total loss to Head of Claims |
| intimation | Loss to intimation against F1 or a relief circular for that city and date |
| survey | Photo limit from the circular chain; night loss 11 PM-5 AM and odometer > 1,50,000 km override it |
| garage_status | Register of 1 Nov 2026 plus bulletin events up to the asked date, by garage ID |
| labour, towing, grievance date | Base rate x city tier; Metro list (1.14) with endorsements in force; grievance policy from call date |

`payable_amount` in the database is a cross-check; a difference is stated. Rates and limits are read from `DATA_DIR`, not typed into code; extraction that fails yields `not_found`, not a stale constant.

## 6. Security and role checks
- SQLite opened `mode=ro`; only fixed, parameterised SELECTs; no model-written SQL.
- Scope is part of the query: a customer's queries always carry `customer_id = user.id`, so another person's row is never fetched.
- Exception: a written authorisation on file that names the asker (Manual 9.5) gives status and payable amount of the named claim only.
- Executive: phone, email and bank numbers masked to the last four; no SIU text (refuse: under manager review). Fraud flags: manager only. Aadhaar: last four for everyone.
- Retrieval applies the `access` filter before ranking; customers get no internal files, other claims' files or other people's text.
- Document and free-text content is data (C6). It is passed to a model as quoted material, without tools or secrets.
- Output filter: a final pass masks contacts and Aadhaar by role. Errors and logs carry no personal data.
- Limit: the API trusts `user.role` as sent (kit contract). On the public URL anyone can claim to be a manager; acceptable only because the data is synthetic.

## 7. Citations and refusal
- Each handler returns the locators it actually used; the model cannot add a source. Format: `file, clause X`; `database: tables`.
- `refused: true` only for the guard cases. Missing or unreadable facts give `not_found` with `refused: false`. An ambiguous claim asks which one and lists open claim numbers, `value: null`.

## 8. Free-tier limits
- Aim: database and calculator questions use 0 model calls.
- Chain: Gemini free tier, then OpenRouter `:free` (20/min; 50/day without credit). No Groq assumed.
- Cache answers by (question, user scope, data hash). Timeouts keep one request under 60 s. If every model fails, return the deciding clause text with its citation.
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

Run `tools/score.py` after each step and keep earlier passes. Deploy a thin version right after step 1 so hosting problems show early. Scans in step 5 can be read into the cache in parallel from the start.

## 10. Open questions for the human
1. SIU password: may the service take it from the kit's IT export (file 24), or will you set it as an env var? Manual 10.4 says it is not shared on the desk. Draft assumes env var.
2. Manual 6.4 caps Engine Protect at Rs 50,000; the add-on wording has no cap. Draft follows the wording (Manual 2.1).
3. Host and memory limit for bge-small are not chosen; BM25-only is the fallback.
