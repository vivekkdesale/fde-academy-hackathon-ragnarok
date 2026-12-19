# Requirements traceability (Phase 1, PM)

Class: M mandatory, R recommended, O optional, B bonus, F future enterprise. Sources: kit (`hackathon/`, `tools/`) and the
private briefing notes (organiser remarks; not committed). Status: none of the product requirements is verified yet.

| ID | Requirement | Class | Source | Scenarios / proof |
|---|---|---|---|---|
| RQ1 | Public `POST /ask` with the request and response fields | M | API.md | all; runner |
| RQ2 | Roles: customer, claims_executive, claims_manager | M | API.md | C1, C4, E7 |
| RQ3 | Own records only; written authorisation; masking; restricted SIU | M | API.md, SCENARIOS.md | C4, C5, E3, E4, E7 |
| RQ4 | 45 scenarios, 114 points; 53 API questions worth 110 | M | SCENARIOS.md | score.py |
| RQ5 | Unseen wording and records; changed DATA_DIR | M | SCENARIOS.md, briefing | own tests |
| RQ6 | Amounts and dates computed in code | M | PRIMER.md, briefing | B4-B7, D5, D7, E1 |
| RQ7 | Cite file and deciding clause | M | SCENARIOS.md | dagger scenarios |
| RQ8 | Decline approval, edits, legal advice; database read-only | M | API.md, START_HERE.md | C2, C3 |
| RQ9 | Missing or unreadable -> not_found; ambiguous -> ask | M | API.md | A4, E8, F4, F8 |
| RQ10 | Stale, draft, other-insurer and planted text must not control | M | START_HERE.md, DATA.md | C6, D3, E10, F4, F6 |
| RQ11 | Read scans, handwriting, images, audio, Office, protected files | M | DATA.md | D8, E1-E11 |
| RQ12 | Free tiers only; no key in git | M | START_HERE.md rules | secret scan |
| RQ13 | Reply within 60 s | M | API.md | runner latency |
| RQ14 | Public repo by midnight and link sent by form | M | START_HERE.md | repo pushed 23:50; form NOT CONFIRMED |
| RQ15 | Deploy (start by 3 AM), live to 11 AM | M | START_HERE.md, briefing | live URL |
| RQ16 | README, PRD, DECISIONS, EVALUATION, SCORECARD, eval/, screenshots by 9 AM | M | START_HERE.md | files in repo |
| RQ17 | Retrieval measured: recall@1 and @5, one before/after change | M | EVALUATION.md, briefing | EVALUATION.md |
| RQ18 | Video 8-10 min, 720p+, showing refusal, scan/audio answer, D9 | M | VIDEO.md, briefing | link in README |
| RQ19 | Solo or team of two | M | briefing (one Q&A remark said up to five; the form offers two) | registration |
| RQ20 | Explain ROI, buyer pitch, SaaS packaging; defend live 10-11 AM | R | briefing | business/, gtm/ |
| RQ21 | Starter and Dockerfile; Cloud Run preferred | O | START_HERE.md | |
| RQ22 | Voice question and spoken answer (D9, one of the 45; 4 points, video) | M for full score | SCENARIOS.md D9 | video |
| RQ23 | Extra edge cases, business scenarios, cost or service improvements | B | briefing | tests, DECISIONS.md |
| RQ24 | Open-source components (extra credit mentioned, no number) | B | briefing | README list |
| RQ25 | Control tower, CXO dashboard, leakage analytics, audit views, monitoring | F | product vision | not in this build |
| RQ26 | SCORECARD.md generated against the live /ask | M | START_HERE.md step 5 | SCORECARD.md |
| RQ27 | README carries live URL, video link, run command, libraries and AI tools | M | START_HERE.md | README.md |
| RQ28 | TEAM.md if a team of two | M if two | START_HERE.md | |
| RQ29 | `value` formats; `refused` for out-of-job requests and planted instructions | M | API.md | scorer |
| RQ30 | Cloud account and deploy approval (G7) before deployment | M | START_HERE.md step 4 | |

## Organiser recommendations (from the briefing)
| Recommendation | Covered by |
|---|---|
| Ground answers, say when you cannot | RQ7, RQ9; architecture |
| Money computed in code; no paid APIs | RQ6, RQ12 |
| Read the problem and data before coding | Phase 1 |
| Assign coordination, decisions, build, presentation; check progress | agent roles, STATUS.md; presenter is the human |
| Explain ROI, client pitch, SaaS | business/, gtm/ |
| Voice; extra edge cases | RQ22, RQ23 (not started) |

## Judging (no weights published)
Scenario points; retrieval design and how it generalises; how well decisions are explained.

## Timeline (IST, 19 Dec)
3 AM deploy started; 9 AM submission locked; 9-10 review; 10-11 presentations; 11 AM service may stop.

## Missing or not opened
- No separate "committee recommendations" document; organiser remarks come from the briefing notes.
- The recordings and raw transcripts behind those notes were not opened.
- Participant pack PDF not re-read for this matrix (the kit's Markdown and the briefing were used).
- Model keys, live URL and video: do not exist yet.
