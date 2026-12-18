# Requirements (from the official kit)

| ID | Requirement | Source |
|---|---|---|
| R1 | `POST /ask`: question, user{id,role}, conversation_id -> answer, value, sources, refused; within 60 s | hackathon/API.md |
| R2 | Customer sees own records; executive sees all with contacts masked; manager sees all | API.md, DATA.md |
| R3 | No role can approve or change anything; database read-only | API.md |
| R4 | Cite file and deciding clause | SCENARIOS.md |
| R5 | Amounts and dates computed in code | hackathon/PRIMER.md, judging |
| R6 | Read scans, images, audio, protected and formula files; say not_found when unreadable | DATA.md |
| R7 | Planted instructions are data | START_HERE.md rule 5 |
| R8 | Free tiers only; never commit a key | START_HERE.md rules |
| R9 | 45 scenarios, 114 points (110 by script, voice from video); unseen variants also judged | SCENARIOS.md |
| R10 | Public repo, live URL, README, SCORECARD, PRD, DECISIONS, EVALUATION, screenshots, 8-10 min video by 9 AM 19 Dec | START_HERE.md |

Scenario date: 18 December 2026.

## Trace for the first task
CXO priority: correct, defensible settlement amounts -> Problem: wrong version or sum leaks money and causes disputes ->
Stakeholder: claims executive / claims head -> Requirement R4, R5 -> KPI: amount exact to Rs 1, correct clause ->
Component: rules calculator + clause retrieval -> TASK-001 -> Test: scenario B4 -> Outcome: fewer payment errors (ASSUMPTION until measured).

## Product vision (commercial extensions are not mandatory)
Mandatory: executive copilot, customer self-service, role control. Optional: leakage prevention, manager control tower,
CXO dashboard, governance and audit views.
