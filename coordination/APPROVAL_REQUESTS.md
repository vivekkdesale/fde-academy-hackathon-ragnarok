# APR-001 (approved): problem, scope and project setup

**Decision required**
1. G0 problem: LaneSure customers and claims staff need correct, cited, role-safe answers about coverage, status, amounts and authority from about 100 mixed files and a claims database.
2. G2 scope: the official 45 scenarios and submission files. Commercial extensions (control tower, CXO dashboard, leakage prevention) are not built tonight, only described.
3. Setup: make this folder its own git repo with a baseline commit; create the public repo `fde-academy-hackathon-ragnarok` and push; create `.venv`, install `app/requirements.txt`, run the starter against the scenarios for a baseline.

**Justification:** the kit requires a public repo (due by midnight, now past) and everything needs a measured baseline and a rollback point.
**Alternatives:** A) all three (recommended). B) 1 and 2 only, you create the repo. C) 3 with these process files kept out of the public repo.
**Evidence:** hackathon/START_HERE.md, API.md, SCENARIOS.md; coordination/REQUIREMENTS.md.
**Risks:** A publishes these agent files, including your name. Check no key is in the push.
**Depends on:** your GitHub account; a free Groq or OpenRouter key in app/.env for the baseline (app/.env does not exist yet).
**Time:** 9 AM IST 19 Dec is the submission deadline; hosting should start by 3 AM (hackathon/START_HERE.md).
**If approved:** SA drafts a short architecture and BA the business case; next request is G3 plus G4 TASK-001.
**If rejected:** all agents stay idle; nothing is built.
**Human action regardless:** send the repo link through the WhatsApp form now and tell organisers if you are late.

Reply: `APPROVE G0 G2 SETUP APR-001`, or `REJECT APR-001` with a reason.

---
# APR-002 (approved): one plan, architecture, first task, push

**Conflict found:** the public repo (commit 03cb4ea, 23:50) already holds AGENTS.md, PLAN.md and HANDOFF.md from an earlier session. They record RAG-001 (B4) as approved by you at 23:42; no RAG-001 code was found on disk. They differ from this setup on agent rules, model keys (Gemini + OpenRouter, no Groq) and test folder.
**Recommendation:** keep that history; merge both AGENTS.md (six agents plus its hard rules); TASK-001 = the RAG-001 brief in HANDOFF.md, with tests in tests/ instead of eval/; accept the architecture draft with its defaults (SIU password from an env var, Engine Protect follows the wording).
**Alternatives:** A) as recommended. B) drop this six-agent setup and run RAG-001 with one developer (faster, no independent review). C) replace the old documents with the new ones.
**Evidence:** PLAN.md, HANDOFF.md, architecture/ARCHITECTURE.md, evaluations/BASELINE_SCORECARD.md (starter: 2 of 110).
**Risks:** REV returned CHANGES_REQUIRED on the architecture (3 HIGH, 5 MEDIUM, reviews/ARCH-001_REVIEW.md); SA fixed them and REV re-reviewed: PASS_WITH_OBSERVATIONS. None of the 3 HIGH affects TASK-001. The push publishes agent files and your name. Build time is short.
**Impact:** approval starts DEV on TASK-001 only and publishes the local commits. Rejection: nothing is built or pushed.
**Also open, not blocking:** G1 business case (business/BUSINESS_CASE.md).

Reply: `APPROVE G4 TASK-001, APPROVE G3, APPROVE PUSH (APR-002)`, or say which part to change.
