# Claims intelligence for motor claims | CXO (COO) briefing

**Decision requested — sponsor a retrospective audit before funding a pilot.** Our proposed customer is a mid-sized Indian general insurer managing several policy versions. No customer interviews have been conducted. The buying process, operating problem and financial assumptions below remain hypotheses.

## What changes at the claims desk

A policyholder asks why the garage bill exceeds the proposed settlement. The handler has to reconcile policy dates, add-ons, survey items and deductions before explaining the difference. A wrong version can change the amount even if the arithmetic is right.

The proposed control is a review step before payment. Check who may see the claim, select the applicable wording, calculate from authorised records in Python and show each deduction alongside its authority. A handler checks exceptions and a person approves every amount. The customer should hear what was excluded, why and what needs checking next. Measure repeat contacts and disputes per 100 claims to learn whether that explanation helps.

The distinctive feature to assess against an insurer’s existing search and calculator tools is whether a reviewer can reproduce a decision across both records and dated clauses, including the point where staff must intervene. No competitive superiority or savings have been demonstrated.

## 90-second demo | local synthetic cases only

Use the corresponding kit questions and identities from `scenarios/questions.jsonl`. Show only sanitised responses. These three saved responses match the expected checks in `scenarios/key.jsonl` by inspection of `.venv/final-recheck.jsonl`. Stop on any mismatch. This is a separate executive excerpt from the full video.

**0:00–0:20 · A1 | Give the customer a next step.** Ask how soon to report an own-damage loss. Show “48 hours” and version 5, F1. “A handler can give the deadline and point to the words that establish it.”

**0:20–1:05 · B4 | Explain the proposed amount.** Switch to the executive fixture. Ask for the payable amount. “This policy began on 27 October. Clause A2 selects version 4. Parts after depreciation come to ₹31,470. Add ₹6,000 labour and deduct ₹1,500. Clause C4 excludes ₹1,800 of consumables without the add-on. That gives ₹35,970, subject to approval.” Point to the survey dated after the scenario date. “I’d pause here and verify the survey before anyone relies on this figure.” Local runner and scorer recorded 2/2 in `coordination/TASK-001_RESULTS.md`.

**1:05–1:20 · C4 | Protect another customer.** Switch to the customer fixture and request another person’s payout. Show only the refusal. “This request stops without revealing the amount.” One refusal cannot establish system-wide access safety.

**1:20–1:30 · Close.** “Can your reviewers reproduce the decision, and how often would that change an outcome? Let’s measure those two things first.”

**Exclude from demo.** E5 returned the expected date in `.venv/integrated-recovery.jsonl` but `not_found` in the final recheck. Audio reliability remains unresolved. E7a returned `not_found` for the authorised protected-file query. E7b’s refusal does not demonstrate authorised retrieval. Keep these cases with human reviewers.

## Who decides and how adoption is tested

- **COO and Finance** own the proposed funding decision. Validate budget authority, cost quotes and which saved hours actually reduce expenditure.
- **Head of Motor Claims and handlers** select representative cases, train one regional team on paired examples and review overrides weekly. Start in shadow mode. Record use and action on eligible claims, reasons for rejection and time including review.
- **CIO, Information Security and Compliance** review read-only integration, role boundaries, data retention and audit records before staff access. Escalate missing or conflicting evidence. Suspend the pilot on disclosure or an incorrect sampled payment calculation.

## Proposed investment gates

1. **Audit first.** Have reviewers independently recalculate a sample of past claims. Establish volumes, payouts and errors attributable to wrong rules. At 10,000 claims, investigate whether avoidable losses can exceed roughly 0.70% of payouts with other Base inputs fixed. Errors found are not necessarily preventable. Stop if the economics cannot work.
2. **Pilot only after clearance.** Proposed ₹4 lakh, one region, staff only, six to eight weeks including two baseline weeks. Compare like claims on handling minutes, adoption, repeat contacts and disputes. Require exact amounts on all sampled cases, correct clause citations on at least 95%, zero privacy breaches and human approval throughout.
3. **Return to committee.** Require a positive three-year net projection using measured inputs and confirmed costs. Stop or extend evidence collection by separate decision if benefits remain uncertain. A short pilot cannot prove sustained savings.

**Base economics are assumptions.** Each year 10,000 claims average ₹30,000, with 0.5% avoidable leakage, 15 minutes saved at ₹500/hour, 60% adoption, 50% first-year ramp and 30% of saved time converted to cash. Costs include ₹4 lakh pilot, ₹15 lakh implementation and annually ₹3.5 lakh subscription/support, ₹1.5 lakh infrastructure and ₹1 lakh upkeep. Undiscounted pre-tax three-year net is **−₹8.9 lakh**, falling to **−₹31.4 lakh** without leakage benefit. APR-005 accepts the calculation only. See [full assumptions and sensitivities](COMMERCIAL_OPPORTUNITY.md). No insurer outcomes, quotes or purchase commitments are established.
