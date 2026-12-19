# Industry research: motor own-damage claims

**Basis.** External facts come only from `coordination/SOURCE_VERIFICATION.md` (pages opened by the PM, 19 Dec 2026). "Kit" means the hackathon files. Everything else is marked **ASSUMPTION**. LaneSure is fictional. No customers or insurers were interviewed.

**Before presenting (REV finding 5).** Say the source status on any slide: the IRDAI rules are "IRDAI Master Circular, 5 Sep 2024"; the leakage figures are "vendor slides, undated"; the Reliance General result is "company statement, 2020, not independently verified".

## 1. How motor insurers earn and lose money

- **ASSUMPTION:** insurers earn premium and investment income, and pay claims, claim handling, acquisition and operating costs, and fraud.
- **Primary source:** general insurance, **all lines, not motor own-damage**, had a gross incurred claims ratio of 78.1% in FY2024-25 (73.0% the year before) and a net ratio of 82.9%.
  - Source: [GI Council Yearbook 2024-25](https://www.gicouncil.in/Year-Book/GIC_Yearbook_2024-25.pdf); publication date not recorded.
  - Evidence: PDF pages 18 and 66.
- **ASSUMPTION:** claim cost and handling efficiency are executive concerns.
- No verified motor own-damage ratio is available.

## 2. Claims problems

A claim runs from intimation to survey, assessment, approval by a person with authority, and payment (Kit: `hackathon/PRIMER.md`, section 1).

The amount owed depends on (Kit: `PRIMER.md`, section 2):

- the policy start date, which picks the wording version
- part material, car age, two deductibles and add-ons
- a total-loss threshold, and circulars or bulletins in force for a period
- wording that prevails over the FAQ and brochure, which are wrong in places

The kit's data room includes scans, a handwritten note, a recorded call, protected and damaged files, drafts and stale copies (Kit: `hackathon/START_HERE.md`).

**ASSUMPTION:** real claims desks face similar version and document problems.

## 3. Leakage

**ASSUMPTION (definition):** leakage is paying more or less than the policy requires.

- **VENDOR (a consultancy's own slides, undated; not an industry benchmark):** one Australian insurer's **motor and home** leakage ranged from under 1% to over 9% across state offices. The same slides say leakage is "typically 2%-10%".
  - Source: [SlideShare presentation](https://www.slideshare.net/MarkRayner1/claims-leakage-presentation-with-narration); no publication date.
  - Evidence: slides 4 and 13.
- There is no verified Indian or motor own-damage leakage rate. The ROI leakage input in `gtm/COMMERCIAL_OPPORTUNITY.md` remains an **ASSUMPTION**; these slides do not validate it.
- **ASSUMPTION (likely sources):** wrong wording version, depreciation or deductible; missed add-on limits; a superseded circular; inflated estimates; fraud. A rule-aware assistant addresses rule errors more than inflated estimates or fraud.

## 4. Delays and regulation

**Primary source:** IRDAI Master Circular on Protection of Policyholders' Interests 2024, ref. IRDAI/PP&GR/CIR/MISC/117/9/2024, dated 5 September 2024 ([IRDAI](https://irdai.gov.in/web/guest/document-detail?documentId=5625747)).

| Rule | Evidence (circular page) |
|---|---|
| Motor losses of ₹50,000 or more need a registered surveyor | p. 134 |
| Surveyor allocated within 24 hours of reporting | p. 134 |
| Survey report within 15 days, with a per-day penalty | p. 134 |
| Insurer decides within 7 days of receiving the survey report | p. 134 |
| No claim rejected or closed for want of documents or delayed intimation | pp. 107, 120 |

- Verified in the PM's addendum of 19 Dec 2026. Later amendments have not been checked.
- **ASSUMPTION:** LaneSure's fictional late-reporting rules would need a compliance check against the last rule above before real use.
- **ASSUMPTION:** delays come from survey scheduling, missing documents, rule look-up, referrals and follow-up queries.

## 5. Existing solutions

These are **VENDOR claims, not independently verified**. Each page was opened by the PM on 19 Dec 2026; no publication date is recorded.

| Vendor (own site) | What its site states |
|---|---|
| [Tractable](https://tractable.ai/) | AI damage assessment for insurers |
| [Shift Technology](https://www.shift-technology.com/) | Agents for claim handling, fraud, coverage and liability |
| [CCC](https://www.cccis.com/) | AI-powered claims and repair platform for insurers, focused on auto claims |

- Products were not tested or compared. Coverage and claim-handling agents may overlap with this product.
- **ASSUMPTION (positioning):** there is room for a cited, rule-aware question-and-answer layer over an insurer's own documents and claims records, working beside claims and estimating systems. We have not checked whether others already offer it.

## 6. AI case study

- **COMPANY STATEMENT, not independently verified:** Reliance General reported claim intimation to settlement in under an hour, against 10-12 days before.
  - Source: [Autocar Professional](https://www.autocarpro.in/news-national/reliance-general-insurance-uses-microsoft-azure-aitech-for-rapid-claim-settlement-77996), 21 December 2020.
  - Evidence: article opened by the PM.
- The claim types and volume covered are not established here. Do not promise this result for this product.

## 7. CXO priorities

All **ASSUMPTION**:

1. Control claim cost and leakage.
2. Settle faster and reduce complaints.
3. Meet regulatory duties and show why an amount was paid.
4. Protect customer data.
5. Handle more claims without matching headcount growth.

## 8. Economic buyer and buying committee

All **ASSUMPTION**.

| Role | Part in the decision | Desires | Fears | Frustrations |
|---|---|---|---|---|
| COO (economic buyer) | Funds | Lower cost and leakage | No measurable result | Payback that cannot be shown |
| Head of Motor Claims (sponsor) | Owns the pilot | Consistent settlements | A confident wrong answer | Disputes, escalations |
| CIO or IT head | Technical approval | Read-only, low-effort integration | Fragile system, running cost | Scattered sources |
| Compliance and Risk | Can block | Traceable decisions | Regulatory breach | No record of why |
| Information Security | Can block | Masked data, role control | Leak, planted instructions | Data sent outside |
| Claims manager | Influences | Fewer routine questions | Errors approved in their name | Unclear limits |
| Claims executive (daily user) | Adoption | Quick answer with source | Blame for a tool's error | Searching many files |
| Procurement and Finance | Terms and budget | Clear cost | Lock-in | Unproven vendor claims |

## 9. Measurable opportunities

All **ASSUMPTION**; measure a baseline first.

| Opportunity | Measure |
|---|---|
| Fewer calculation errors | Share of sampled claims exact to ₹1 |
| Fewer wrong-rule decisions | Share using the version and circular in force |
| Faster look-up | Minutes per query |
| Shorter claim cycle | Days from intimation to settlement |
| Defensible deductions | Share of deductions with a cited clause |
| Fewer disputes | Grievances and reopened claims per 100 claims |
| Privacy control | Out-of-role disclosures (target none) |

**Validate first:** leakage rate, minutes per query, claim volume, current IRDAI timelines and the budget holder.

## Unverified, not used

None of these supports any finding above.

| Claim | Why not used |
|---|---|
| Slowdown in motor own-damage premium growth (Business Standard) | Page returned HTTP 403 |
| Vendor estimate of leakage as a share of claims paid (Hyland) | Page returned HTTP 404 |
| Liberty General shorter claim cycle and windshield automation (ITIJ) | Page returned HTTP 403 |
| "Deductions must be justified" (Business Standard) | Page returned HTTP 403; not found in the IRDAI circular |
| Guidewire capabilities | Page returned HTTP 429; not opened |
