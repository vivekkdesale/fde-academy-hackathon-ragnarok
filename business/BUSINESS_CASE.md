# Business case: claims-desk assistant for motor own-damage claims

LaneSure General Insurance is fictional and its data is synthetic (`hackathon/START_HERE.md`). Anything marked **ASSUMPTION** is unvalidated: no customer interviews, market research or time studies were done. ROI figures are illustrative, not a forecast, quote or commitment.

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
| Economic buyer: COO or Head of Claims with budget | Lower cost and leakage per claim | Paying for a tool nobody uses | Unclear payback |
| Sponsor: Head of Claims | Consistent, defensible settlements | A confident wrong answer | Disputes and escalations |
| Technical approver: CIO or IT head | Read-only, low-effort integration | Fragile system, unplanned cost | Messy source files |
| Risk approver: Compliance, Risk, Information Security | Traceable answers, masked data | Privacy breach, planted instructions | No audit trail |

| User | Needs | Access (`hackathon/API.md`) |
|---|---|---|
| Claims executive | Amount, rule and source quickly | All claims, contacts masked |
| Claims manager | Referrals, approval limits, fraud flags | Everything |
| Customer | Status and payable amount in plain words | Own records only |

No role can approve or change anything through the assistant (`hackathon/API.md`).

## KPIs

Targets are **ASSUMPTION** unless a source is given. None has been measured yet.

| KPI | Target | Basis |
|---|---|---|
| Payable amount correct | Exact to ₹1 | `coordination/REQUIREMENTS.md`, trace |
| Deciding clause cited | At least 95% of answers that need one | ASSUMPTION |
| Data shown outside the user's role | Zero cases | R2; zero tolerance is ASSUMPTION |
| Response time | Within 60 seconds | `hackathon/API.md` |
| Scenario points | Report achieved out of 114 | `hackathon/SCENARIOS.md` |
| Staff minutes saved per claim | 15 | ASSUMPTION |
| Payment error rate, disputes, grievances | Lower than pilot baseline | ASSUMPTION |

## ROI (illustrative)

Annual benefit = claims x (minutes saved / 60) x hourly staff cost, plus claims x average payout x leakage avoided. Net = benefit minus running cost. All inputs are **ASSUMPTION**.

| Input | Low | Base | High |
|---|---|---|---|
| Claims per year | 5,000 | 10,000 | 20,000 |
| Staff minutes saved per claim | 8 | 15 | 20 |
| Loaded staff cost per hour | ₹400 | ₹500 | ₹600 |
| Average payout per claim | ₹25,000 | ₹30,000 | ₹35,000 |
| Leakage avoided, share of payouts | 0.2% | 0.5% | 1.0% |
| Running cost per year (production) | ₹8 lakh | ₹6 lakh | ₹5 lakh |
| One-time integration cost | ₹20 lakh | ₹15 lakh | ₹12 lakh |

| Result (calculated from the inputs) | Low | Base | High |
|---|---|---|---|
| Value of staff time | ₹2.7 lakh | ₹12.5 lakh | ₹40 lakh |
| Leakage avoided | ₹2.5 lakh | ₹15 lakh | ₹70 lakh |
| Net per year | -₹2.8 lakh | ₹21.5 lakh | ₹105 lakh |
| Payback on one-time cost | None | about 8 months | about 1 month |
| Three-year net, undiscounted | -₹28.5 lakh | ₹49.5 lakh | ₹303 lakh |

**Sensitivity:** one input moved to its Low or High value, others at Base (net per year, ₹ lakh).

| Input | At Low | At High |
|---|---|---|
| Claims per year | 7.8 | 49.0 |
| Leakage avoided | 12.5 | 36.5 |
| Minutes saved | 15.7 | 25.7 |
| Average payout | 19.0 | 24.0 |
| Staff cost per hour | 19.0 | 24.0 |
| Running cost | 19.5 | 22.5 |

- Claim volume and leakage matter most, so measure them first.
- At Base values, benefit covers running cost from about 2,200 claims a year; this excludes the one-time cost.
- With no leakage benefit at all, Base net is ₹6.5 lakh a year.
- Saved time is capacity, not cash, unless it reduces overtime, outsourcing or hiring.

## Proposed pilot (ASSUMPTION, not an offer)

1. Six to eight weeks, one region, claims executives and managers first; customers only after privacy review.
2. Two weeks of baseline: minutes per query, payment error rate, disputes.
3. Run beside the current process; a person still checks and approves every amount.
4. Continue only if sampled amounts and citations meet target, no privacy breach occurs, and measured benefit supports the Base case.

## Main risks

| Risk | Response (design intent, not yet verified) |
|---|---|
| Wrong version or superseded rule | Version and date metadata; cite the clause |
| Unreadable source | Say not_found; do not guess (R6) |
| Instructions planted in data | Treat as data (R7) |
| Over-reliance on answers | No approvals by the assistant (R3); human review |
