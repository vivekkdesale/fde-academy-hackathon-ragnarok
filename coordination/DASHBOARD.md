# RAGnarök | Claims desk delivery dashboard

**19 Dec 2026 · 07:33 IST · 1h 27m to the 09:00 IST deadline**

**Business outcome:** commercially viable insurance claims intelligence that improves traceability, service quality and decision support. It is a controlled business capability, not just a RAG chatbot. Savings and adoption remain hypotheses until customer baselines and a pilot are measured.

**Method:** preserve business-first discovery and commercial design—select by evidenced business value, verify numbers against independent sources, and distinguish total claim value from realizable savings. Preserve agentic delivery—bounded tasks, independent review, regression evidence, human decisions and explicit rollback paths.

## Executive snapshot

| Measure | Verified result | State |
|---|---|---|
| Automated suite | 169 passed, 0 failed across tests and B4 in scorer mode | PASS in PM run; QA rerun pending |
| Official API evaluation | All 53 questions answered; **107/110 points**, **43/44 scenarios** | E7a fails; E5 passes with cached offline model configured |
| Video evaluation | D9 voice in/out, 4 points | NOT TESTED; current evidence is 103/114 |
| B4 payable | Standard and Consumables amounts returned by local tests | Technical evidence exists; TASK-001 awaits human acceptance |
| Phase 1 | Conditionally accepted for implementation with discovery obligations open | OPEN; not complete |
| Deployment and submission | No G7, deployment, push or submission receipt | NOT READY; form status UNKNOWN |

Fresh results confirm 107/110 API points. The earlier 103/110 rerun omitted the cached model setting and used the wrong auth mode; it is superseded. The 53-question run used the local app with LLM calls disabled. It is not production or deployed evidence.

## Evidence before claims

| Claim | Evidence | What it supports |
|---|---|---|
| Deterministic claim calculations and citations work for most scored examples | Fresh 53-question run; 42/44 scenarios pass | Continue the local MVP; fix and independently retest failures |
| Business ROI is positive | Not proven; costs, volumes, leakage, adoption and buyer authority are unvalidated | Do not promise savings; retain customer interviews and baseline measurement |
| Login is secure | DEV implemented server-verified hackathon demo accounts, salted scrypt hashes, 30-minute sessions, logout, per-account throttling and fail-closed configuration. External browser speech was replaced with local-only offline dictation. | Synthetic accounts only; latest REV re-review and QA retest pending |
| Protected SIU evidence is available | No hackathon-authorized credentials established | Preserve access restrictions and safe refusal; E7a remains blocked |

## Traceability: CXO priority to measurable outcome

The authoritative committee matrix remains RQ1–RQ30 in coordination/REQUIREMENTS_MATRIX.md; the scenario matrix maps all 45 scenarios and 114 points in evaluations/SCENARIO_MATRIX.md. Their existing research and evidence are retained. This crosswalk links them to current delivery:

| Business chain | Existing evidence / requirement | Capability and task | Acceptance evidence | Business outcome |
|---|---|---|---|---|
| CXO priority: improve claims service and control leakage → claims teams face slow lookups, inconsistent rule application and avoidable rework | BUSINESS_CASE.md and discovery records; RQ20; discovery and buyer evidence remain open | Read-only claims intelligence, traceable answers and deterministic calculations; TASK-002–005 | RQ1–10; B1–B7, C1–C6, D1–D7, F1–F8; 169 tests and fresh scorer run | Measure lookup time, payment errors, disputes, rework and adoption against a customer baseline; none measured yet |
| Customer experience: give a clear answer or safe refusal with a checkable source | RQ7–10, RQ13, RQ18, RQ22, RQ29 | Retrieval, citations, refusals, audio and voice; TASK-004–008 | 43/44 API scenarios pass; E5 passes with cached offline model; E7a fails; D9 synthetic local voice is built but not checked with a human-spoken question | Measure resolution time and user trust; interviews and pilot validation remain open |
| Financial viability: distinguish total claims from realizable savings; quantify cost to serve | Business discovery and ROI calculation are accepted conditionally; assumptions and validation gaps remain; RQ20 | Deterministic calculation, workload baseline, operating-cost and pilot model; TASK-003, TASK-009/010 | Scenario amounts/citations, measured latency/cost, customer-validated volume and leakage assumptions | No savings claim until a pilot measures costs and benefits; current ROI is not commercially validated |
| Readiness and governance: secure data, appropriate roles, auditable operation | RQ2–3, RQ8, RQ11–15, RQ30; public-repository exposure remains an open risk | Server-verified identity, access controls, safe document handling, monitoring and deployment controls; TASK-002, TASK-006, TASK-009 | Login/session and spoofing tests; safe E7 behavior; security review; G7 and operating/SLA evidence | No production access or deployment until identity, governance, cost and service targets are approved |
| Committee decision: build, buy or partner; cloud or on-prem; approve budget and adoption | RQ20–21, RQ25, RQ27, RQ30; SA feasibility and cost evidence remains open | Architecture options, implementation/adoption path, budget and operational model; TASK-009/010 | Architecture review, cost model, SLA/monitoring plan and explicit G7/G8/G9 decisions | Decision deferred until feasibility, security and commercial evidence are reviewable |

Innovation and competitive differentiation must be demonstrated through controlled, clause-cited, data-backed answers, scenario coverage and an auditable workflow—not claimed from a chatbot label. Committee coverage and all 45 scenarios remain tracked; no requirement or scenario is silently removed.

## Delivery gates

| Work package | Current position | Next evidence |
|---|---|---|
| TASK-001 B4 | B4 scenario and Consumables regression pass locally. REV still finds a HIGH out-of-period eligibility defect after the permitted review rounds; human acceptance is not recorded. | Human disposition required; do not mark TASK-001 accepted. |
| TASK-002 API, login and access | Demo login implemented with per-account throttling and 60-second UI timeout. DEV reports 169/169 tests and headed Chrome sign-in/logout, owner access, cross-account denial, mobile and offline dictation PASS. | Latest REV re-review and QA independent retest pending; verify spoofing, account switching, multi-tab logout, masking and scorer isolation. |
| TASK-003 calculations | Official calculation scenarios pass in the fresh run. | Independent REV and QA verdicts for edge cases and citations. |
| TASK-004/005 retrieval and dated rules | Scored scenarios pass in the fresh run. | Close prior review findings and record independent retest. |
| TASK-006 documents | OCR/image paths exist; damaged audit and E7 remain open. E7a returns not_found; E7b safely refuses. | Keep E7 blocked without explicitly authorized access. Verify unreadable-file handling. |
| TASK-007 audio | E5 passes when the app is started with cached HF_HOME and offline model settings; it returns not_found without them. | Keep the environment explicit and verify repeatability. Never store the expected answer. |
| TASK-008 frontend | DEV replaced third-party browser speech with local offline dictation; synthetic-speech headed check passes. | D9 remains unverified with human speech; keep the 4 video points unclaimed. |
| TASK-009 deployment | Preparation only; no G7. Public repository risk unresolved. | Hold until security review, G7 and build-context checks. |
| TASK-010 submission | PRD and walkthrough materials are partial; form remains UNKNOWN. | Confirm form and receipt, then finish submission evidence. |
| TASK-011 regression | 169 tests pass in PM scorer-mode run. QA independently passed 165 before the latest code and four tests. | QA independently reruns the current code; REV reviews the latest fixes. |

## Dependency path

```text
TASK-001 defect + human acceptance
              ↓
TASK-002 API, demo login and access ──→ TASK-003 calculations
              ↓                              ↓
         TASK-004 retrieval ──→ TASK-005 dated rules
              └──────────────┬───────────────┘
                             ↓
             TASK-006 documents + TASK-007 audio
                             ↓
             TASK-008 frontend + headed Playwright
                             ↓
            QA regression → REV independent review
                             ↓
          human acceptance → G7 deployment decision
                             ↓
           form confirmation → G8/G9 submission
```

Keep E7 blocked unless authorized access is established. Do not deploy, push or submit without the required human authorization. Preserve all planned work and discovery obligations.

## Herdr team under rag-codex-PM

PM is t28. Recovered Codex conversations are children of t28.

| Role | Terminal | Last observed state |
|---|---:|---|
| BA | t2r | idle |
| SA | t2q | idle |
| DE | t2d | idle |
| DEV | t2f | idle |
| REV | t2g | idle |
| QA | t2h | idle |
| GTM | t2j | idle |
| DEV2 / DEV3 / DEV4 / DEV5 | t2k / t2m / t2n / t2p | idle |

Task assignment, approval records and file ownership still govern all work.

## Public repository and submission risk

Project records report that the public repository history contains the supplied IT export with a password for a protected SIU file. PM has not read or used that value. The authorized human should restrict repository access and request credential rotation from its issuer. No repository change or push was made here. Submission form and receipt remain UNKNOWN.

## Repeatable local checks

Run from the project root:

```sh
DESK_MODE=scorer HF_HOME="$PWD/.venv/hf" HF_HUB_OFFLINE=1 LLM_CHAIN='' PYTHONDONTWRITEBYTECODE=1 PYTEST_ADDOPTS='-p no:cacheprovider --tb=short' .venv/bin/python -m pytest tests evaluations/b4 -q
DESK_MODE=scorer HF_HOME="$PWD/.venv/hf" HF_HUB_OFFLINE=1 LLM_CHAIN='' .venv/bin/python -m uvicorn app:app --app-dir app --host 127.0.0.1 --port 18741
HF_HOME="$PWD/.venv/hf" HF_HUB_OFFLINE=1 LLM_CHAIN='' .venv/bin/python tools/runner.py --url http://127.0.0.1:18741/ask --questions scenarios/questions.jsonl --out .venv/final-recheck.jsonl
.venv/bin/python tools/score.py --answers .venv/final-recheck.jsonl --scorecard evaluations/LOCAL_SCORECARD.md
```

For manual browser checks, provision synthetic accounts with app/DEMO.md, start DESK_MODE=demo, and use headed Chromium. DEV’s temporary-account login check passed; QA must still independently verify switching, multi-tab logout, masking, citations and mobile behavior. Do not send confidential audio to browser speech services. Local tests do not prove deployment readiness.
