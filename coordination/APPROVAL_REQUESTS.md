# APR-001 (open): problem, scope and project setup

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
