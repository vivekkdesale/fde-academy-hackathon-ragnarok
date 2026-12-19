# Rulings (P1-SA closure). Recommendations only; the human decides.

Read: wordings v3, v4, v5; SOP; Surveyor Guidelines; Manual; all circulars of 2025 and 2026; rate tables; bulletin of 14 Dec; staff.csv; API.md; scenarios, key, scorer. Other bulletins not read.

## 1. Photo-assessment limit: Rs 50,000 or Rs 60,000

### Evidence
| Source | In force | Scope | Says |
|---|---|---|---|
| Wording v3, v4, v5, clause F3 | By policy start date | All claims | "An estimate above ₹50,000 needs a physical survey; a smaller estimate may be assessed on photographs." |
| SOP 2.3, section 4 | Reviewed 4 Nov 2026 | All | "Assign a physical survey when the garage estimate exceeds ₹50,000." |
| Surveyor Guidelines 5, S2 | 1 Aug 2026 | All | "Survey physically when the estimate exceeds ₹50,000." |
| Circular 2026/33, paras 1-2 | 15 Sep to 19 Oct | Collision | "up to ₹75,000"; "Physical surveys continue for flood claims whatever the estimate." |
| Circular 2026/36, para 1 | From 20 Oct | | "Circular LS/CL/2026/33 on photo assessment is withdrawn" |
| Circular 2026/41, paras 1, 3 | Rain losses 20-30 Nov | Pune, Kolhapur, Satara | "Where the assessed payable amount is up to ₹50,000, the claim may be settled on photographs" |
| Circular 2026/43, para 1 | From 14 Dec, no end date | Collision, all places | "up to ₹60,000. This replaces the limit in SOP section 4 for collision claims." |
| Circular 2026/43, paras 2-3 | | | "Flood claims are not covered"; Manual "4.6 and 4.7 still require a referral or a physical survey whatever the estimate." |
| Manual 4.2 | 1 Apr 2026 | All | Limit is SOP section 4 "as varied by any circular in force on the date the survey is assigned. Read the whole chain" |

### Precedence (Manual section 2)
- 2.1 puts the wording above "this manual, the SOP, a bulletin, the customer FAQ or the brochure". Circulars are not in that list.
- 2.2: "A circular in force prevails over this manual and the SOP for the period, places and claims it names. It does not change the wording unless it says so expressly".
- 2.3: the later circular prevails only "to the extent it replaces or withdraws the earlier one".

So 43 validly replaces the SOP limit (not because it is newer). It does **not** say it changes clause F3. **The conflict between F3 (Rs 50,000) and 43 (Rs 60,000) is real and the documents do not fully resolve it.** For estimates above Rs 50,000 and up to Rs 60,000, Manual 4.2 (the desk rule) allows photographs while F3 (the contract) says a physical survey is needed.

### Scenario behaviour
F7 ("Up to what garage estimate can a collision claim be assessed on photographs today") expects 60000 and a source naming Circular LS-CL-2026-43. E9b expects a physical survey because of the night-time loss, whatever the limit.

### Recommendation
| Case | Answer |
|---|---|
| Collision, survey assigned on or after 14 Dec | Rs 60,000; cite 2026/43 para 1 and Manual 4.2; add one sentence that wording clause F3 still states Rs 50,000 |
| Collision, assigned 15 Sep - 19 Oct | Rs 75,000 (2026/33), same caveat |
| Collision, assigned at other times before 14 Dec | Rs 50,000 (SOP 4, F3) |
| Flood | Rs 50,000; for the 20-30 Nov West-3 rain losses, 2026/41 para 3 tests the **assessed payable**, not the estimate |
| Odometer above 1,50,000 km, or night-time loss | Referral (4.6) or physical survey (4.7), whatever the limit |

**Human decision:** confirm this, or require Rs 50,000 as contractual (that loses F7, 3 points). Ask the Head of Claims, in a real deployment, to amend F3 or the circular.

## 2. Surveyor and head_of_claims

### Evidence
| Question | Finding |
|---|---|
| API roles | API.md: `user.role` is "`customer`, `claims_executive` or `claims_manager`" |
| Scenario users | Customers, ST-003 (claims_executive), ST-031 (claims_manager). No other role |
| Entities | staff.csv: ST-019 to ST-030 are `surveyor`; ST-036 is `head_of_claims` |
| Approval authority | SOP 5: "The Head of Claims approves anything above that, and every constructive total loss." Also Manual 8.3 and Circular 2026/44 para 3. Surveyors have none |
| Surveyor limits | Manual 4.4: "A surveyor never discusses the likely payable amount with the customer or the garage." No data-access rule found |
| Head of Claims access | Manual 10.3: SIU findings "shown only to Claims Managers and the Head of Claims". Circular 2026/29 and DATA.md name Claims Managers only |
| Evaluation | No scenario or scorer check for another role |

### Recommendation
- Neither is a login persona. Both stay entities: names in data, and "Head of Claims" as an answer to "who may approve".
- A request with `role` of `surveyor`, `head_of_claims` or anything else unknown: `refused: true`, `value: null`, no sources, no data, a short line naming the supported roles. Fail closed, including general document questions.
- Do not map `head_of_claims` to manager, and give it no access, until the human defines the role.
- A staff member's ID does not grant a role; the sent role is used (API.md: "Treat the user as already signed in"). Production needs the role from a sign-in system.
