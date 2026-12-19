HANDOVER_ID: HO-UI-DOCK-001-EXT
TASK_ID: UI-DOCK-001 (proposed; PM to assign)
FROM_AGENT: EXT (the owner's direct Claude session, not one of the team agents)
TO_AGENT: PM
TIMESTAMP: 19 Dec 2026, after the 09:00 IST submission deadline
APPROVAL_REFERENCE: None recorded. Owner's words in chat: "i want agent to be as a dock in all the personas. not like tighten in the view." / "can you move this question to PM? so development would be in terms of agents?" / "this requirement to be in the PM". The PM must get its own G4 before further implementation.

OBJECTIVE: The Lane agent is a dock for every persona (customer, claims executive, claims manager, CXO). The page makes room for it; no table column or content is hidden or squeezed out.

APPROVED_SCOPE: To be confirmed by the owner. Stated so far: agent about 35% of the window; dock in all personas.

COMPLETED_WORK:
- app/static/lanesure.html: right-hand full-height dock at 35vw with Hide / Ask Lane for claims executive and manager; customer helpdesk docked the same way.
- Docs (uncommitted, separate request): CXO named as key decision maker in README.md, PRD.md, business/BUSINESS_CASE.md, gtm/COMMERCIAL_OPPORTUNITY.md, gtm/CXO_BRIEF.md.

MODIFIED_FILES: app/static/lanesure.html, README.md, PRD.md, business/BUSINESS_CASE.md, gtm/COMMERCIAL_OPPORTUNITY.md, gtm/CXO_BRIEF.md. Nothing committed, pushed or deployed. Untracked video/LaneSure_3min_cxo.mp4 is an outdated draft.

EVIDENCE: Local run on 127.0.0.1, 1536x864: claims table clipped width 0 px for executive (7 columns) and manager (8 columns, including Fraud). Screens checked for executive, manager, hidden dock and customer.

TEST_RESULTS: Layout check as above PASS. pytest NOT_EXECUTED. Scorer NOT_EXECUTED. Independent REV and QA NOT_EXECUTED.

OPEN_ISSUES:
1. CXO has no agent. demo_ui.py returns 403 to stakeholder accounts for chat. A CXO dock needs an owner decision on what it may answer. Proposal: aggregate figures only, no claim-level or personal data, no /ask role.
2. Video (outside the repo, ~/Movies/lanesure-video) still shows the earlier chat layout; re-capture after the dock is accepted.

ASSUMPTIONS: "All personas" includes CXO. Below 821 px wide the earlier stacked layout stays.

OWNER_DECISION (supersedes open issue 1): asked "Should the CXO agent answer from totals only, as I suggest?" the owner replied "yes". The CXO dock answers from aggregate figures only: no claim-level or personal data, no /ask role. This settles scope; it is not a G4.

RISKS: The live site and README differ from the local files. The submission deadline has passed; ask the organisers before pushing or deploying.

RECOMMENDED_NEXT_ACTION: PM records the requirement, asks the owner about the CXO agent and G4, then DEV finishes, REV reviews, QA checks every persona at 1280, 1536 and 1920 px.

HUMAN_APPROVAL_REQUIRED: Yes (G4, CXO agent scope, any push or deploy).

STATUS: PARTIALLY_COMPLETE
