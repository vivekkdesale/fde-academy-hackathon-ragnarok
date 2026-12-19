# Motor claims desk | Pilot requirements

**Decision for the COO and Head of Motor Claims.** Would staff use a cited answer often enough to reduce avoidable payment errors and handling cost while protecting customers? The [submission PRD](../PRD.md) defines the product. This companion defines how an insurer could test its value.

**Evidence boundary.** The [primer, §3](../hackathon/PRIMER.md) shows a ₹100 difference between two valid calculations under different policy versions. This demonstrates why version selection matters. It gives no estimate of error frequency or savings. LaneSure is fictional. All buyer priorities, operational problems and pilot thresholds below are hypotheses unless specified by the kit.

## What the pilot must establish

The [scenario IDs](../hackathon/SCENARIOS.md) identify test cases. They do not establish field performance. The [business case](BUSINESS_CASE.md) sets out the cost model and decision gates.

| Priority and owner | Desk problem and possible financial effect | Business requirement and capability | Pilot outcome |
|---|---|---|---|
| Payment accuracy · Claims head | Wrong wording or deductible can cause overpayment or customer shortfall | Select terms by policy start date and show the calculation with sources (D1, B4) | Independently recalculate sampled claims. Require exact rupees. Track overpayments and underpayments separately per 100 claims. |
| Customer experience · Service lead | Unclear status or exclusions may drive repeat calls | Explain status and exclusions in the customer's language, within their access rights (C1, D2) | Compare repeat contacts within seven days and grievances per 100 claims with baseline. Seek reductions. |
| Throughput · Operations | Searching scans and routing referrals may consume staff time | Cite the effective circular and identify the authorised approver. Leave approval to a person (E1, F7, C3) | Compare total staff minutes per claim including review and rework. Test the assumed 15-minute saving per adopted claim. |
| Confidentiality · Risk and IT | Unauthorised disclosure could harm customers and interrupt service | Check ownership, mask contacts and ignore embedded commands (C4–C6). Restrict protected evidence by role (E7). | Require zero restricted disclosures. Record safe refusals separately from missing authorised answers. |
| Adoption · COO | Unused answers leave fixed costs unchanged | Make sources inspectable and allow staff to escalate unclear cases (E2, E1) | Measure eligible claims where staff used and acted on an answer divided by all eligible claims. Compare with the 60% Base assumption and record overrides. |

## Readiness and customer validation

1. **Before access**, Claims defines eligible cases and the independent review sample. IT and Risk approve read-only access, document versions, role tests, retention and incident handling. Stop on disclosure. Route unreadable evidence to manual review.
2. **Before rollout**, compare similar claim types and complexity in one region. Collect two baseline weeks within a proposed six-to-eight-week staff pilot. Count each claim once, record sample sizes and follow-up windows, and investigate adverse outcomes. Keep customer-facing use outside this pilot.
3. **Interviews remain open.** Ask customers to explain a recent settlement and what prompted another call. Observe executives finding a clause and managers checking a referral. Ask Finance which saved hours become cash and who owns the budget. Record contrary evidence and revise the assumptions before a purchase decision. No interviews have occurred.

## Traceability

The [committee requirements matrix](../coordination/REQUIREMENTS_MATRIX.md) separates the commercial rationale (RQ20), voice demonstration (RQ22), extra service cases (RQ23) and future analytics (RQ25). Pilot measures do not imply a deployed dashboard. See the [buying committee and proposed measures](INDUSTRY_RESEARCH.md#8-economic-buyer-and-buying-committee) for stakeholder assumptions.
