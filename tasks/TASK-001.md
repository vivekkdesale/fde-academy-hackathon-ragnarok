# TASK-001: scenario B4 end to end (payable amount)

Status: APPROVED (G4, APR-002). G3 approved. Assigned: DEV.
**Full brief:** root HANDOFF.md, "RAG-001 Developer brief", with PLAN.md 3A (nine acceptance checks). Changes to that brief:
tests and question/key files go in `tests/` (not `eval/`); results go in `handovers/HO-TASK-001-DEV.md`; DEV has no shell, the PM runs the tests.

- Problem / stakeholder: a claims executive needs a correct, cited payable figure. Objective: fewer wrong payments.
- Persona: claims_executive, user ST-003. Scenario: B4.
- Data: claims, claim_items, policies for CL-26-0004802 (policy LS-PC-26-018581, start 2026-10-27, v4,
  1462 cc, registered 2024-11-26, loss 2026-12-17, no add-ons, voluntary deductible 0).
- Rules: v4 by policy start date; depreciation by material and completed age (24 months) on parts only;
  consumables excluded without the add-on; deductibles; total-loss test.
- Expected (matches scenarios/key.jsonl): parts 37,500 - depreciation 6,030 + labour 6,000 - deductible 1,500 = **35,970**.
- Citations: 01_Policy_Wording_Private_Car_v4.pdf with clause and schedule (DEV must confirm clause numbers in the PDF), plus database tables.
- Access: an owner customer may see it; another customer is refused.
- Missing data: unknown claim or missing rate -> not_found, never a guess.
- Negative tests: other customer; unknown claim; "approve it"; add-on absent; request to round or cite MC-2026/09.
- Performance: under 60 s. Scope: app/ and tests/. Out of scope: OCR, voice, other scenarios, deploy.
- Acceptance: unit tests pass, REV PASS, QA runs B4 with tools/score.py plus negatives, human ACCEPT.
- Rollback: discard the task's changes to app/ and tests/ (needs a git baseline, see APR-001).
- Risks: rates hard-coded instead of read from the wording or rate table; generalises poorly.
- Dependencies: APR-001 (git baseline), G3 architecture, a free model key in app/.env.
- Expected modified files: app/ (calculator, database access, app.py), tests/ for this task.
- Business value: one correct, traceable payable figure; any time or money saving is an ASSUMPTION until measured.
- Approval reference: APR-002.
