# Discovery closure matrix | 19 December 2026 | READY_FOR_REVIEW

## Latest evidence takes precedence over pending checks below

REV t20 returned PASS_WITH_OBSERVATIONS on the addendum and matrix (turns 1 and 2). BA t1w, SA t1x, DE t1y, GTM t22 and QA t21 provided read-only gap checks. REV confirmed the 13-task coverage, evidence links, mapping and suspension. These findings supersede specific pending checks in the original review snapshot below.

* **T08/T10 verified observation.** REV independently heard the registration at 48–64 seconds, checked the date context and supported 23 December. Do not repeat listening. Automated extraction and BL-01/02 remain open.
* **T06 verified vendor attribution.** REV opened the alternate ClaimCenter page. No independent efficacy claim. Original blog remains excluded. Finding 5 still needs presenter checks.
* **T04/T09 and T07 verified scope.** REV corroborated the rule distinctions in Delta and negative base arithmetic, not runtime behavior or commercial outcomes.
* **T13 blocked.** PM checked the configured origin against GitHub metadata, which returned public. REV saw no receipt evidence. Neither the PM mailbox result nor public visibility establishes submission.

The 28 rows are work items including downstream gates, not 28 original tasks. No new phase review round or human acceptance is claimed.

Companion to [the evidence addendum](DISCOVERY_DELTA.md). No approval, deferral, register update or implementation. Original T numbers come from [closure register](CLOSURE_REGISTER.md). Build numbers use [BACKLOG_45](BACKLOG_45.md), which renumbered tasks after 001. Legacy ingestion maps to 004/006, database to 002, difficult formats to 006/007 and deployment to 009. Preserve 011 regression across all builds. Estimates are remaining hands-on time unless marked elapsed. External waits excluded. Rows overlap and must not be summed.

**State** V = verified evidence component only, A = awaiting human acceptance, I = incomplete, B = blocked, D = approved interview deferral for hackathon only. No new deferral proposed. **Impact** Y gates the named work only, N can progress separately, S gates submission or release evidence. All new corrections require independent review and human acceptance. No original task meets full completion policy yet.

Evidence keys link to [business case](../business/BUSINESS_CASE.md), [industry](../business/INDUSTRY_RESEARCH.md), [sources](SOURCE_VERIFICATION.md), [GTM](../gtm/COMMERCIAL_OPPORTUNITY.md), [data](../discovery/DATA_DISCOVERY.md), [DE](../discovery/BLOCKERS_DE.md), [QA](../evaluations/BLOCKERS_QA.md), [matrix](../evaluations/SCENARIO_MATRIX.md), [RQ](REQUIREMENTS_MATRIX.md), [architecture](../architecture/ARCHITECTURE.md), [CR](../architecture/CHANGE_REQUEST.md), [rulings](../architecture/RULINGS.md), [AR](../reviews/ARCH-001_REVIEW.md), [REV](../reviews/PHASE1_REVIEW.md), [gates](APPROVALS.md). Delta means the evidence addendum above. Build and scenario columns indicate exposure, not credit.

## 1. Business discovery

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T03 BC-001 BA | A/N | Business case and industry §§7–9 identify desk tasks, sponsor, alternatives and KPIs. REV 4 closed | Accept hypothesis with named measures and limitations. Keep service benefit unmeasured | G1 decision, separate from G0 | 010 / all indirectly | 5–10 min |
| T06 BA + PM | I/N | Sources 1,7,8 and addendum give page references. REV 5 partial | Presenter checks GI Council pp18,66 and IRDAI pp107,120,134. Record scope and check amendments before any current-law claim | Presenter confirmation or retain dated attribution only | 010 / none directly | 15–30 min |
| T06 BA | I/N | Sources 4,5,9,10 and Delta separate vendor accounts from independent evidence | Independently verify alternate Guidewire reference. Retain exclusions for growth, Hyland, Liberty and unsupported deductions. No Indian motor leakage benchmark established | Human disposition of 5 after round two | 010 / none | 10–20 min plus external evidence |

## 2. Customer discovery

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T03/T06 BA | D/N | Stakeholder map only, no interviews. Gates APR-004 interviews only | Interview claims staff, claims head and budget holder. Record pain, frequency, buyer, budget, adoption objections and disconfirming evidence | Human arranges access and authorizes outreach. Customer-facing research requires privacy review | 010 / none directly | 2–4 h plus scheduling |
| T03/T06 BA + GTM | B/N | Industry §9 metrics and data §7 grievance sample | Measure query minutes, errors, rule versions, cycle time, cited deductions, disputes/reopens and privacy against a dated baseline. Separate synthetic from insurer data | Insurer access and consent, no assumed deferral | 010 / all indirectly | 2 weeks elapsed within pilot |

## 3. Commercial discovery

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T07 GTM | A/N | V for arithmetic only, REV 4/7/10. GTM low −47.6, no leakage −31.4, base −8.9, high +164.4 ₹ lakh over three years | Accept corrected sensitivity and replace old report item 8 in pitch. No positive base return | Human accepts analysis separately from funding | 010 RQ20 / none | 10 min |
| T07 GTM + BA | B/N | GTM volume pricing, break-even estimates and costs assumed | Verify volume, payouts, avoidable leakage via sampled recalculation, labour realization, adoption, price tolerance, supplier quotes and build vs buy. Re-run sensitivity with sourced inputs | Buyer, finance, procurement and audit access. Authorize validation separately | 010 / none | 1–3 days plus quotes |
| T07 GTM | B/N | GTM two-stage pilot proposed | Security and compliance review, one-region staff pilot. Sampled amounts exact, citations ≥95%, no breaches, measured three-year net positive to proceed. Record negative result if failed | Sponsor, permissions and separate funding decision. No spending authorized | 010 / unseen cases | 6–8 weeks elapsed including baseline |

## 4. Data discovery

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T08/T10 DE + QA | I/Y for automated extraction | Delta audio heard, Manual 11.2 and R2. DE found no existing transcript | Independently check recording and year context. BL-01/02 require derived date and missing-input fallback with no constant | Approve local transcription method before install. No upload | 007 / E5 | 5–10 min check, 30–60 min tool trial |
| T08/T10 DE + SA + QA | B/Y manager path | DE and Manual 10.3 support restriction. No protected text read | Authorized isolated runtime read, manager citation, executive refusal, safe missing-key startup, zero content or credential in logs, caches or repo. BL-03–06 | Owner authorizes manager-only use via environment secret and dependency check. Do not send password in chat | 006 / E7a,b | 20–40 min after access |
| T08/T10 DE + QA | B/N for recovery | DE reports PdfStreamError. Matrix D4 uses bulletins | Seek clean copy or permission for repair on copy. Until readable, log damage and return not_found. BL-07 startup and no inferred findings | Human chooses replacement or repair. Fallback does not close recovery | 006 / no scored dependency, D4 independent | 10–30 min plus replacement |
| T08 DE + QA | I/N | Data §§2,5,9 and DE I1–10. Nine tables checked, CSV matches, 50 bulletins and circulars read | Preserve sampling limits. Check remaining page/image conflicts, file statuses, decoding, tracked changes, authority labels and protected exclusions. Record unchanged input hashes and reasons for failures | Approved tools for uncovered formats, no general SIU ingestion | 004–007 / D8, E1–E11, C6 | 30–60 min |
| T08/T10 DE + QA | I/N | Data §§5–7, REV confirmed G-114 anomaly. 16 future surveys, 53 claims without items | Track future dates, missing items, duplicate names, suspended cashless status, missing authorization dates, region, engine and relief facts. Surface cause/remarks conflicts. No inference from illegible fax. Use dated chat evidence | Escalate unresolved material source conflicts. No source edits | 001–006 / B4–7, D4,D8,E1,E3,E8,E9 and variants | 20–40 min |

## 5. Technical discovery

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T04/T09 SA | A/N | CR 1–2, gates, Delta and rulings resolve F7 on paper | Align stale matrix note. Verify 33/36/43 dates, collision scope, F3 distinction, 41 assessed payable and night/odometer overrides | Confirm N2 disposition, no fresh threshold choice unless disputed | 005,006 / F7,E9,D8 relief variants | 10–15 min |
| T04/T08/T09 SA + DE | I/Y scan acceptance | CR 5, matrix E1 and Delta image discrepancy | Confirm image-first extraction even with text layer, log conflict, test desk, cause, intimation and approval boundaries. No global reduction of SOP threshold | N1 disposition, OCR route and install permission if needed | 003,006 / B3,E1a,b,D8 | 15–30 min |
| T04/T09 SA + QA | I/Y access acceptance | CR 3, rulings and API roles. SOP §5 and Manual §8.3 distinguish approval authority | Verify user against staff/customers. Refuse unknown roles and actions. Explain payable-based authority, Head for constructive total loss, no surveyor authority. Confirm public Manual sections and ambiguous role/ID mismatch policy | Owner resolves any conflict with API. No new login role | 002,003,006 / B3,C1–6,D6,E1,E3,E4,E7 | 15–25 min |
| T04/T09 SA | A/N | APR-002 wording default and matrix F2. REV confirms A1 v5 F1 | Reconcile stale architecture questions. Preserve add-on wording over Manual cap and policy-effective version for actual claims | T09 acceptance. Secret handling remains separate | 003,004 / A1,F2,D5 | 5–10 min |
| T04 SA + QA | I/N | AR O1–O3 and LOW 9–11 | Define narrowing terms and tune cutoff on paraphrases. Mark inferred prior garage status. Record state loss on restart, manager masking decision and C6 safe summary versus refusal. Meet two-page constraint | Human ruling on manager masking and session persistence if needed | 002,004,005,009 / A4,C6,D2,D4,D6,E4,F4,F5 | 25–45 min plus tests |
| T09/T11 SA + PM | I/Y hosting only | Architecture §10 and feasibility list BM25 fallback and free-tier limits | Confirm RAM, host, free keys if used, parsing dependencies, fallback and latency budget | Human cloud account, install approvals, G7 separately. No key needed for B4 | 004,006–009 / retrieval, D9, live API | 15–30 min |
| T01/T02 PM + REV | I/N | Herdr roster, simulated handovers, starter scorecard 2/110 | Verify DE/GTM simulation and gate probe, independently check baseline evidence and accept setup. Discovery responses alone do not prove gate enforcement | Owner acceptance after independent checks | 011 / baseline only | 15–25 min |
| T05 DEV suspended | B/Y build only | HO-TASK-001-DEV, unexecuted tests | Hold B4 unit, key, scorer, REV and QA checks outside discovery. No implementation credit | Explicit resume and dependency authority | 001 then 002 / B4 | 20–30 min plus fixes |

## 6. Committee requirements validation

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T10 QA | I/N | V for mapping only, 45 unique scenarios, 114 points. Matrix unresolved 1–8 | Reconcile source changes after review. Check actual locators, both masked numbers, no leak on refusal and missing vs clarification separately from scorer | E5/E7 dependencies above, no reduced checks | 002,004,006,007,011 / A3,E2a,E6a,E9a,E10,E4,C3,C4,E3b,E7b,A4,F8 | 15–25 min plus tests |
| T11 PM + QA | I/N | RQ1–30 mapped from kit and briefing, no separate committee document identified | Check pack, original recording/transcript provenance and any inconsistent recommendation. Mark inaccessible items. Preserve RQ20–25 commercial, optional stack, D9, bonus cases, open-source list and future scope | Organizer clarification or original materials, no scope cut | 008,010,011 / D9 and unseen variants | 20–45 min plus access |
| T10/T11 QA + PM | I/S | RQ1–13,17,22–24,26,29 specify checks | Capture API, access, citation, format, integrity, free-tier, secrets and 60 s results, changed DATA_DIR and unseen cases. Recall@1/@5 before and after, 53 API items/110 and D9 video/4 separately | Approved builds and live URL. Product verification remains NOT_EXECUTED | 001–011 / all 45 | 10 min per change plus 30–60 min final |
| T11/T12 PM + REV | A/N review artifact, I for residuals | REV two rounds, 2/3/4/7/8/9/10 and N3/N4 closed | Reconcile draft report, closure, requests, backlog numbering and dated findings. Preserve audit trail and distinguish recorded decisions from verified outcomes | Human disposition of 1,5,6,N1,N2,N5. No third fix round without escalation | 010,011 / F7,E1,E5,E7 | 15–25 min after decisions |

## 7. Administrative submission requirements

| Task / owner | State / impact | Done and evidence | Remaining work and acceptance | Dependency and human decision | Build / scenarios | Effort |
|---|---|---|---|---|---|---|
| T13/T11 human + PM | B/S urgent | RQ14 public push reported 23:50. Delta mailbox check inconclusive | Verify exact public URL and receipt or human confirmation. If late, submit through official form and retain organizer response | Human confirmation or explicit submission/contact authority and form access | 010 / whole entry | 5–10 min plus response |
| T11 PM + human | I/S | RQ19,28 briefing conflict on team size | Confirm registration and solo/pair status, TEAM.md if pair. Resolve larger-team discrepancy with organizer | Human registration evidence | 010 / whole entry | 5–10 min |
| T11 PM + QA + human | B/S deliverables | RQ15,16,18,26,27,30 checklist only | Public service through 11 AM, live scorecard, README links/run/libraries/AI, PRD, DECISIONS, EVALUATION, eval and screenshots. Verify 8–10 min 720p+ video with refusal, scan/audio and D9 by 09:00 IST | Hosting, results, presenter, G7–9 and explicit publication authority | 008–010 / all, especially D9 | 60–90 min plus hosting and recording |

No administrative proof substitutes for a product test. All specialists were assigned read-only analysis. DEV received no assignment. Independent checks of this addendum do not reopen closed research or count as a third review of the prior phase.
