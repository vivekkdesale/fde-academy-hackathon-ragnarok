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

---
# APR-003 (open): G0, business problem and discovery
**Problem:** claims staff and customers need correct, cited, role-safe answers about motor own-damage coverage, status, payable amount and authority, where the rule changes by date and region. (Confirms the G0 in APR-001, now with discovery.)
**Customer / buyer:** a motor insurer's claims operation (LaneSure, fictional); economic buyer COO or Chief Claims Officer (ASSUMPTION).
**Positioning:** a cited, rule-aware claims-desk assistant beside the claims system; it never approves.
**Evidence:** coordination/PHASE1_REPORT.md. **Outcomes to measure:** amounts exact to Rs 1, clause cited, zero out-of-role disclosures, minutes per query.
**Alternatives:** A) leakage audit of past claims (bigger value story, no evidence or baseline, not what is scored). B) customer self-service only (narrower, weaker buyer case). Recommended: the problem above.
**Rulings needed:** (i) photo limit: apply Circular 2026/43 (Rs 60,000) within its scope; (ii) surveyor and head_of_claims roles: refuse, since the API has three roles.
**Gaps:** unvalidated demand; unopened sources; REV findings partly open.
**Reply:** `APPROVE G0 APR-003, RESUME DEV`, or say what to change. It approves no new task, install, deploy or push.

---
# APR-004 (open): revised G0 and closure decisions (replaces APR-003)
**G0 problem:** claims staff and customers need correct, cited, role-safe answers on coverage, status, payable amount and authority,
where the rule changes by date and region. Buyer: COO (ASSUMPTION). Positioning: cited claims-desk assistant; never approves.
**Weakness to accept:** demand unvalidated; Base-case 3-year ROI negative. Evidence: coordination/CLOSURE_REPORT.md.
**D1** Confirm the repository form was sent, with proof, or send it now and tell organisers.
**D2** Approve CR-001 (photo limit Rs 60,000 for collisions assigned from 14 Dec, stating the F3 difference; OCR over text layers; unknown roles refused).
**D3** Defer with your approval: customer interviews; audio (E5) until a transcription tool is approved; SIU file (E7) until you supply its password;
damaged audit; your own opening of the two primary sources before 10 AM.
**D4** Resume TASK-001 (B4). DEV stays paused without it.
**Reply:** `APPROVE G0, APPROVE CR-001, APPROVE DEFERRALS D3, RESUME TASK-001 (APR-004)`, or name the parts you want.
