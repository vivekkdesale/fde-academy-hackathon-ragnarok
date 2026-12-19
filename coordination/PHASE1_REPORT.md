# Phase 1 report: business discovery (19 Dec, draft for G0)

Nothing external was verified: web items are unopened search summaries. No customer was interviewed. No product code was run except the starter baseline.

1. **Industry:** premium in, claims and handling cost out (ASSUMPTION). General insurance, all lines, FY2024-25 gross incurred claims ratio 78.1% vs 73.0% (GI Council, unopened). business/INDUSTRY_RESEARCH.md.
2. **Business problems:** shown in the kit: the right answer depends on policy date, circulars and mixed-format files. That real insurers suffer wrong payments from this is NOT validated.
3. **Target CXO and buyer:** COO (or Chief Claims Officer); sponsor Head of Motor Claims; budget from claims operations. All ASSUMPTION.
4. **Stakeholders:** CIO, Compliance and Information Security can block; claims managers influence; executives use it. INDUSTRY_RESEARCH 8.
5. **Discovery findings:** commonest-looking desk questions: why paid less, is it covered, was I late, who approves, my status (discovery/DATA_DISCOVERY.md 8; not counted).
6. **Competition:** current manual process; Guidewire, Tractable, CCC, Shift; insurer AI projects; in-house RAG. No uniqueness claim can be made.
7. **Value proposition (hypothesis):** the payable amount and the deciding clause, so a person can check and approve faster and consistently. It never approves.
8. **Commercial:** per-insurer SaaS banded by claim volume; 6-8 week pilot. Base ROI Rs 21.5 lakh a year, about 8 months payback; Low case loses money; without leakage benefit, Rs 6.5 lakh. No ramp-up, pilot cost or discounting.
9. **Data:** wordings v3-v5, circulars, bulletins, SOP, manual, rate tables, scans, images, audio, 9-table database.
10. **Data quality:** cashless claims at suspended or not-yet-added garages; duplicate garage names; damaged, protected and unreadable files; planted instructions. Coverage is partial.
11. **Requirements:** coordination/REQUIREMENTS_MATRIX.md (RQ1-RQ30).
12. **Organiser recommendations:** mapped in the matrix; voice and extra edge cases not started. No separate committee document exists.
13. **Scenario coverage:** all 45 mapped (evaluations/SCENARIO_MATRIX.md); none tested. Starter baseline 2 of 110.
14. **Feasibility:** architecture/FEASIBILITY.md. All 114 points unlikely by 9 AM. (It wrongly says G3/G4 are unapproved; APR-002 approved both.)
15. **Financial assumptions:** 10,000 claims a year, 15 minutes saved at Rs 500 an hour, Rs 30,000 average payout, 0.5% leakage avoided. All ASSUMPTION.
16. **Risks:** time; confident wrong answers; restricted text leaking; free-model quotas; form submission unconfirmed.
17. **Independent review:** CHANGES_REQUIRED (1 HIGH, 5 MEDIUM), reviews/PHASE1_REVIEW.md. Matrix fixed; scenario matrix fix sent to QA; business case (ramp-up, pilot cost) and two wording fixes still open. Not re-reviewed.
18. **Missing:** interviews, baseline metrics, motor leakage figure, model key, live URL, confirmation of the form.
19. **Recommended MVP:** (a) contract, roles, masking, lookups, 16 points; (b) payable and authority calculators, 26; (c) retrieval with citations, 26; deploy a thin version after (a); then cheap difficult-format items. Stop features by 6:30 AM for deploy, scorecard, documents, video.
20. **Next phase:** resume TASK-001 (B4), then approve (a) as the next task.
