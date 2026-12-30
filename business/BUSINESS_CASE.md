# Business case: claims-desk assistant for motor own-damage claims

**Decision requested.** Consider a read-only audit before funding a pilot. The Base case loses ₹8.9 lakh over three years. A purchase decision needs evidence that staff will use the assistant and that verified savings exceed costs.

LaneSure is fictional and its [records are synthetic](../hackathon/DATA.md). [Desk research](INDUSTRY_RESEARCH.md) provides context. Customer interviews and operating baselines remain open. APR-005 in the [approval record](../coordination/APPROVALS.md) accepts the ROI calculation while retaining the unvalidated inputs. No financial return has been observed.

## Problem

Claims staff and customers need answers that depend on which document and which rule is in force.

- The policy start date picks the wording (v3, v4 or v5); circulars and bulletins change rules for a period (`hackathon/PRIMER.md`, section 2).
- The data room mixes scans, images, audio, protected and damaged files, drafts, stale copies and other insurers' papers (`hackathon/START_HERE.md`, `hackathon/DATA.md`).
- The FAQ and brochure are wrong in places (`hackathon/PRIMER.md`, section 2).
- One worked claim pays ₹23,500 under v3 and ₹23,600 under v4 (`hackathon/PRIMER.md`, section 3).

**ASSUMPTION:** in live operations this causes wrong payments, disputes, slow replies and rework.

**Proposed product:** an assistant that answers from the documents and the claims database, cites the deciding clause, computes amounts and dates in code, limits data by role, and declines approvals or changes (`coordination/REQUIREMENTS.md`, R2 to R7). These are requirements, not measured results.

## Buyer and stakeholders

All titles, desires, fears and frustrations below are **ASSUMPTION**.

| Role | Wants | Fears | Frustrated by |
|---|---|---|---|
| Key decision maker and economic buyer: CXO, here the COO (holds the claims operations budget) | Lower cost and leakage per claim | Paying for a tool nobody uses | Unclear payback |
| Sponsor: Head of Motor Claims | Consistent, defensible settlements | A confident wrong answer | Disputes and escalations |
| Technical approver: CIO or IT head | Read-only, low-effort integration | Fragile system, unplanned cost | Messy source files |
| Risk approver: Compliance, Risk, Information Security | Traceable answers, masked data | Privacy breach, planted instructions | No audit trail |

| User | Needs | Access (`hackathon/API.md`) |
|---|---|---|
| Claims executive | Amount, rule and source quickly | All claims, contacts masked |
| Claims manager | Referrals, approval limits, fraud flags | Everything |
| Customer | Status and payable amount in plain words | Own records only |

No role can approve or change anything through the assistant (`hackathon/API.md`).

## Buying decision and value

The [buying committee](INDUSTRY_RESEARCH.md#8-economic-buyer-and-buying-committee) is a hypothesis. Claims must demonstrate that executives prefer checking cited calculations to their existing lookup process. Managers must be able to correct errors before settlement. IT and Risk can block unsafe access. Finance must validate cash savings and Procurement must confirm costs and terms before the COO considers funding.

The [pilot requirements](PRD.md) link each priority to a workflow, scenario and measure. For example, D1 and B4 test rule selection and payment calculation. Only audited, preventable overpayments count as leakage savings. Correcting underpayments protects customers and can increase payouts. Track that cost separately. E1 tests referral routing. Count reduced lookup time as capacity unless Finance identifies an expense that actually falls.

**Revenue assumption.** The model credits no premium growth, retention uplift or additional sales. Repeat contacts and grievances measure service quality. Vendor subscription pricing is hypothetical and vendor margin remains unknown. See [RQ20 and RQ25](../coordination/REQUIREMENTS_MATRIX.md) for the commercial brief and future scope.

## KPIs

Targets are **ASSUMPTION** unless a source is given. Pilot outcomes remain unmeasured. Report kit results separately from operating outcomes.

| KPI | Target | Basis |
|---|---|---|
| Payable amount correct | Exact to ₹1 | `coordination/REQUIREMENTS.md`, trace |
| Correct deciding clause cited | At least 95% of sampled answers requiring one | Proposed pilot minimum. The kit still requires every applicable citation. |
| Data shown outside the user's role | Zero cases | R2; zero tolerance is ASSUMPTION |
| Response time | Within 60 seconds | `hackathon/API.md` |
| Scenario points | Report achieved out of 114 | `hackathon/SCENARIOS.md` |
| Staff minutes saved per claim | 15 | ASSUMPTION |
| Payment error rate, disputes, grievances | Lower than pilot baseline | ASSUMPTION |

## ROI (summary; all inputs ASSUMPTION)

The [commercial model](../gtm/COMMERCIAL_OPPORTUNITY.md) assumes 10,000 annual claims averaging ₹30,000 in Base. It assumes 0.5% avoidable leakage, 15 minutes saved per adopted claim at ₹500/hour, 30% of time value converted to cash, 60% adoption and 50% first-year ramp-up. Pilot and implementation cost ₹4 lakh and ₹15 lakh respectively, plus ₹6 lakh annually for infrastructure, support and rule upkeep. All are illustrative.

**On these assumptions the product does not recover its cost in three years in the Low, no-leakage or Base cases. Only the High case does.**

| ₹ lakh, undiscounted, before tax | Low | No leakage | Base | High |
|---|---|---|---|---|
| Year 1 net | -33.6 | -23.9 | -19.4 | 30.4 |
| **Three-year net** | **-47.6** | **-31.4** | **-8.9** | **164.4** |
| Payback | Never | Never | About 4.7 years | Within year 1 |

- **Sensitivity (Base three-year net, one input changed):** claims a year of 5,000 to 20,000 gives -22.9 to 19.3; leakage of 0.2% to 1.0% gives -22.4 to 13.6; adoption of 40% to 80% gives -18.3 to 0.5.
- **Break-even, other inputs at Base:** about 13,200 claims a year, or about 0.70% avoidable leakage. No evidence supports either.
- With other Base inputs fixed, annual realised benefit must exceed ₹14.8 lakh for positive three-year net. The model estimates ₹11.3 lakh. Meeting the adoption assumption alone cannot justify purchase.

## Proposed pilot (ASSUMPTION, not an offer)

1. Audit past claims with authorised read-only access. Recalculate a sample independently. Proceed only if observed volume and preventable leakage support the [commercial thresholds](../gtm/COMMERCIAL_OPPORTUNITY.md).
2. Run a staff-only pilot in one region for six to eight weeks, including two baseline weeks. Compare minutes per query and per claim, payment errors, repeat contacts and disputes across comparable cases.
3. Keep human approval on every amount. Review overrides and missed referrals weekly. Pause on disclosure. Require separate privacy review before any customer-facing use.
4. Require exact sampled amounts, the citation minimum, zero privacy breaches and positive projected three-year net from measured inputs. Investigate worsening customer outcomes before any expansion. The buyer, budget, willingness to adopt and customer experience still require interviews.

## Main risks

| Risk | Response (design intent, not yet verified) |
|---|---|
| Wrong version or superseded rule | Version and date metadata; cite the clause |
| Unreadable source | Say not_found; do not guess (R6) |
| Instructions planted in data | Treat as data (R7) |
| Over-reliance on answers | No approvals by the assistant (R3); human review |
