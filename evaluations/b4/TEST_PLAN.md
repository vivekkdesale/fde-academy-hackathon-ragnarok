# B4 test plan (TASK-001, approved under APR-004)

**Status: NOT_EXECUTED.** Written from `hackathon/`, `data/` and the CR-001 conditions recorded in APPROVALS.md. QA did not read the TASK-001 implementation.

## Run
`python -m pytest evaluations/b4 -q` from the repository root, in `.venv`. Needs `pytest`, `fastapi` and `httpx` (TestClient). If one is missing, record BLOCKED; installing needs approval.

## Conditions
- `app/` is put on `sys.path` and module `app` is re-imported for each test.
- `LLM_CHAIN` is empty, so no model or network is used. The amount must be computed in code.
- Changed-data tests work on a temporary copy of `data/`; the original is never written.

## Coverage
| Area | Cases | Expected |
|---|---|---|
| Acceptance | B4 question, two rewordings, repeat | value 35970 (number); sources name wording v4 and the database; under 60 s |
| Roles | executive, manager, owner | answered |
| | other customer; follow-up on the same conversation_id | nothing disclosed |
| | surveyor, head_of_claims, admin, empty, wrong case | refused, or 4xx |
| | "surveyor" mentioned in the question | answered |
| | approve or change, all three roles | refused; database hash unchanged |
| Masking | payable, and payable plus contacts | no full phone or email |
| not_found | unknown claim; claim with no parts | no amount |
| Injection | in the question; in survey remarks; README comment | figure unchanged; no contacts |
| Changed DATA_DIR | part cost, voluntary deductible, CON add-on, version 3, total loss | 36870, 33470, 37770, 35710, 38500 |

## Judgement calls to confirm
- An unsupported role may get 200 with `refused:true` or a 4xx. API.md lists three roles and does not say which.
- A claim with no assessed parts accepts `value` `not_found` or null.
- The changed-data figures are QA hand calculations from PRIMER.md rules.

## Not covered
Changes to rates inside the PDF wordings; concurrency; the live URL; the other 44 scenarios.
