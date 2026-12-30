# Commercial opportunity: claims-desk assistant (motor own-damage)

Internal hypothesis document, not sales material. LaneSure is fictional and its data synthetic (`hackathon/START_HERE.md`). No insurer has been interviewed and no product result is claimed. **[A]** = ASSUMPTION.

**Bottom line:** on the assumed inputs, the product does **not** recover its cost in three years in the Low, no-leakage or Base cases. Only the High case does. Fund a pilot only to measure the inputs, not on expected returns.

## Target customer and buyer (all [A])
- **Target customer:** a mid-sized Indian general insurer with about 10,000 motor own-damage claims a year and several policy wordings in force.
- **Key decision maker and economic buyer:** the CXO, here the COO, who holds the claims operations budget.
- **Sponsor and daily owner:** Head of Motor Claims. **Can block:** CIO, Compliance, Information Security.

**Why the COO would buy [A]:** if a pilot shows that wrong-rule payments are material and that cited answers reduce them, the COO can act on claims cost, service time and traceability together. Without that evidence there is no purchase case.

## Why the problem may exist
- In the LaneSure kit, the answer depends on policy start date, circulars and bulletins, across scans, images, audio and stale copies (`hackathon/START_HERE.md`). Whether real insurers have the same problem is **[A]**.
- One worked claim pays ₹23,500 under v3 and ₹23,600 under v4 (`business/BUSINESS_CASE.md`, citing `hackathon/PRIMER.md`). This shows the mechanism, not its frequency or size.
- The IRDAI Master Circular on Protection of Policyholders' Interests 2024 ([IRDAI/PP&GR/CIR/MISC/117/9/2024, 5 Sep 2024](https://irdai.gov.in/web/guest/document-detail?documentId=5625747); primary text checked by the PM, `coordination/SOURCE_VERIFICATION.md`, addendum) requires a registered surveyor for motor losses of ₹50,000 or more, allocation within 24 hours of reporting, a survey report in 15 days and the insurer's decision within 7 days of receiving it, and bars rejecting or closing a claim for want of documents or delayed intimation. That the product helps meet these is **[A]**.

## Problems to test (ranking is [A])
| Problem | Pilot measure |
|---|---|
| Wrong payable amount, over or under | Errors and rupee value on sampled claims |
| Time spent finding the rule in force | Minutes per query |
| Disputes from inconsistent answers | Disputes per 100 claims |
| Personal data shown to the wrong person | Count, target zero |

## Alternatives
| Alternative | What is known | Implication [A] |
|---|---|---|
| Current process (manuals, asking a senior) | Not researched | Main competitor |
| Tractable | Its own site offers AI damage assessment to insurers | Different job; possible complement |
| Claims core systems and other vendors | Capabilities not verified | Assess hands-on before any comparison |
| In-house build or enterprise assistant | Some insurers report using AI for claims (Reliance General, company statement, 2020, not independently verified) | The buyer may build instead |

## Offer (design intent, not a measured result)
The intent is an assistant that names the deciding clause, chooses the version by date, computes money and dates in code, limits data by role, says when a source is missing or unreadable, and approves nothing (`coordination/REQUIREMENTS.md`). A person checks every amount. No uniqueness is claimed.

**SaaS shape [A], not a quote:** one tenant per insurer, read-only integration, priced by claim-volume band. Base: ₹15 lakh implementation, ₹3.5 lakh a year subscription and support, ₹1.5 lakh a year infrastructure. Vendor costs are not estimated, so margin is unknown. Production needs paid services under data-protection terms; free tiers are a hackathon rule.

## ROI model
All inputs are **[A]**. Undiscounted, before tax. "No leakage" is Base with no leakage benefit.

| Input [A] | Low | No leakage | Base | High |
|---|---|---|---|---|
| Claims a year | 5,000 | 10,000 | 10,000 | 20,000 |
| Staff minutes saved per claim | 8 | 15 | 15 | 20 |
| Staff cost per hour | ₹400 | ₹500 | ₹500 | ₹600 |
| Average payout | ₹25,000 | ₹30,000 | ₹30,000 | ₹35,000 |
| Leakage avoidable, share of payouts | 0.2% | 0 | 0.5% | 1.0% |
| Adoption (claims where used and acted on) | 40% | 60% | 60% | 80% |
| Ramp-up in year 1 (years 2-3: 100%) | 40% | 50% | 50% | 70% |
| Saved time turned into cash | 0% | 30% | 30% | 50% |
| Pilot, once (₹ lakh) | 6 | 4 | 4 | 3 |
| Implementation, once | 20 | 15 | 15 | 12 |
| Infrastructure a year | 2 | 1.5 | 1.5 | 1.2 |
| Subscription and support a year | 4.5 | 3.5 | 3.5 | 3 |
| Insurer's rule and document upkeep a year | 1.5 | 1 | 1 | 0.8 |

**Method**
- Potential = claims × minutes/60 × hourly cost, plus claims × payout × leakage share.
- Realised = (time value × adoption × cash share + leakage value × adoption) × ramp.
- Saved time not turned into cash is capacity only.

**Potential against realised (₹ lakh)**
| | Low | No leakage | Base | High |
|---|---|---|---|---|
| Potential benefit a year | 5.2 | 12.5 | 27.5 | 110.0 |
| Realised benefit a year, years 2-3 | 1.0 | 2.3 | 11.3 | 72.0 |
| Three-year net if all potential were realised | -34.5 | 0.5 | 45.5 | 300.0 |

**Three-year realised view (₹ lakh)**
| | Low | No leakage | Base | High |
|---|---|---|---|---|
| Year 1 benefit | 0.4 | 1.1 | 5.6 | 50.4 |
| Year 1 cost, including pilot and implementation | 34.0 | 25.0 | 25.0 | 20.0 |
| Year 1 net | -33.6 | -23.9 | -19.4 | 30.4 |
| Year 2 net (year 3 is the same) | -7.0 | -3.8 | 5.3 | 67.0 |
| **Three-year net** | **-47.6** | **-31.4** | **-8.9** | **164.4** |
| Payback | Never | Never | About 4.7 years | Within year 1 |

**Sensitivity of Base three-year net (₹ lakh; Base -8.9, one input changed)**
| Input | Low value | High value |
|---|---|---|
| Claims a year (5,000 / 20,000) | -22.9 | 19.3 |
| Leakage share (0.2% / 1.0%) | -22.4 | 13.6 |
| Adoption (40% / 80%) | -18.3 | 0.5 |
| Implementation plus pilot (₹26 / 15 lakh) | -15.9 | -4.9 |
| Annual cost (₹8 / 5 lakh) | -14.9 | -5.9 |
| Cash share of time (0% / 50%) | -14.5 | -5.1 |
| Payout (₹25,000 / 35,000) | -12.6 | -5.1 |
| Minutes saved (8 / 20) | -11.5 | -7.0 |
| Staff cost (₹400 / 600) | -10.0 | -7.8 |
| Year-1 ramp (40% / 70%) | -10.0 | -6.6 |

## Conditions for a positive three-year ROI
These are thresholds, not forecasts; the Base inputs are unchanged.

- Three-year net = S × (0.5 + 2) − 3 × 6 − 19, where S is the steady annual realised benefit (₹ lakh). It is positive only if **S > 14.8**. Base S is 11.3.
- S (in ₹) = claims × adoption × (37.5 + 30,000 × leakage share). ₹37.5 is realised time value per used claim: 15/60 × 500 × 30%.

| Changed alone | Base | Needed |
|---|---|---|
| Claims a year | 10,000 | above 13,156 |
| Leakage share | 0.5% | above 0.70% |
| Adoption | 60% | above 79% |
| Average payout | ₹30,000 | above ₹41,833 |
| Cash share of saved time | 30% | above 77% |
| Annual cost, ₹ lakh | 6 | below 3.0 |
| Pilot plus implementation, ₹ lakh | 19 | below 10.1 |

| Claims a year | 5,000 | 10,000 | 15,000 | 20,000 |
|---|---|---|---|---|
| Minimum leakage share | 1.52% | 0.70% | 0.42% | 0.29% |

With no leakage benefit, about 65,800 claims a year are needed. These volume figures hold costs fixed, which favours the case. No input above is evidenced.

## Pilot proposition [A], not an offer
**Proposition:** find out, on the insurer's own claims, whether these thresholds can be met, before paying for implementation. The only evidence today is that the kit's rules change amounts by version and that IRDAI sets claim duties; neither shows the size of any benefit.

| Stage | Measure | Go only if |
|---|---|---|
| 1. Audit of past claims, read-only; a person recalculates a sample | Claim volume, payout, leakage in rupees from rule errors | Leakage meets the minimum for that volume |
| 2. Six to eight weeks, one region, staff only, two weeks of baseline; a person approves every amount | Minutes per query, adoption, disputes per 100 claims, accuracy, privacy | Sampled amounts exact, clause cited in at least 95%, no breaches, and measured inputs give positive three-year net |

Otherwise stop. The pilot budget is the Base ₹4 lakh. Leakage found in an audit is not yet leakage avoided, and a short pilot cannot prove cash savings.

## Objections
| Objection | Response |
|---|---|
| "It will give a confident wrong answer." | Possible. A person approves; measure accuracy first. |
| "The numbers do not pay back." | Correct in three of four cases. The pilot tests volume, leakage and adoption. |
| "We can build it in-house." | Possibly. Compare cost and upkeep. |
| "Privacy and planted instructions." | Controls are design intent and need security review. |

## Also needed before funding
Interviews with claims staff and a Head of Motor Claims; results on questions not used to build it; quoted costs; security and IRDAI compliance reviews; a build-versus-buy comparison.

## Hackathon presentation
Top participants present live in the 10-11 AM window; the kit does not state minutes per team. The video is 8-10 minutes (`hackathon/START_HERE.md`). If commercial points are raised [A]: state the problem, the buyer hypothesis, that returns are unproven and negative over three years at Base, and what a pilot would measure.
