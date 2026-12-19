# Data discovery (DE, Phase 1, closure pass)

Scenario date: 18 Dec 2026 (`hackathon/DATA.md`). All data is synthetic. "Docs" = `data/documents/`.
**Status: document review done except the items in section 9. Database rows were not all read; full-table checks come from the PM's script and cover only what it lists.** Review findings 6 and 9 (`reviews/PHASE1_REVIEW.md`) are addressed in section 0.

## 0. Response to review
**Finding 6, coverage.** The review saw the first version. Since then:
| Item | Now |
|---|---|
| Claims Manual (12 pages), v3 and v5 wordings, field note, chat, authorisation letter, approval emails | Read |
| Fax | Opened; header legible, body illegible |
| Circulars and bulletins | All read (section 3.4) |
| WAV, SIU file, G-114 audit | Still unread (section 9) |
| Calculation rules | v3 and v4 depreciation, compulsory deductible and NCB agree between the wordings and `06_Rate_Tables.xlsx`; the tables do not cover v5 |
| Calculation inputs per claim | Checked in section 5.1 (PM's read-only query of live rows). No payable amount recalculated |

So the scenario matrix's "Expected behaviour" amounts are still **not verified results** (B4-B7, D5, D6, E1 in particular).

**Finding 9, grievance count.** All 90 rows of `grievances.csv`, grouped by message text: 76 ask why the amount paid is lower than the garage bill, 8 ask for the written reason for a rejection (includes GR-00007), 6 ask why a claim is referred. These are counts of synthetic data, not evidence of real complaint rates.

**Corrections to the first version:** Circular 2026/44 limit is ₹1,00,000, not ₹1,60,000 (3.1). The G-131 finding is withdrawn: its cited claims predate the 1 Nov list.

## 1. Sources and provenance
| Source | Format | Standing |
|---|---|---|
| Wordings v3, v4, v5; add-on wording LS-PC-AO 2 | PDF | The contract (A3; Manual 2.1) |
| Circulars, regional memo | PDF, three scanned (33, 41, 44) | Prevail over Manual and SOP for what they name; do not change the wording unless they say so (Manual 2.2, 2.3) |
| SOP 2.3; Manual 1.2 with Annexure C; surveyor and grievance policies | DOCX, PDF | Procedure |
| Weekly bulletins | MD | Record of garage status dates (Circular 2026/14); otherwise report only (Manual 2.9) |
| Rate tables, labour card, 1 Nov garage list | XLSX (formulas, hidden sheets) | Reference; list is changed by later bulletins (Manual 12.1) |
| Database (`.db`, `csv/`) | SQLite, CSV | Record of truth (SOP 10; Manual 13.1) |
| Field note, chat, letter, recording, fax | JPG, PNG, scan, WAV | Part of the claim file (Manual 13.2) |
| Draft v6, `_archive/`, SOP 2.4, proposed endorsements, FAQ, brochure, other insurers | mixed | **Not rules** (Manual 2.4, 2.5, 2.7) |

## 2. Entities and integrity (`.venv/phase1_inputs/integrity.txt`)
| Table | Rows | Link |
|---|---|---|
| customers | 2,400 | |
| policies | 3,000 | customer_id |
| claims | 1,150 | policy_no, garage_id, approver_id |
| claim_items | 4,454 | claim_no |
| surveys | 1,097 | claim_no, surveyor_id |
| payments | 755 | claim_no |
| garages | 120 | |
| staff | 36 | |
| grievances | 90 | customer_id, claim_no |

- Script results: CSV equals `.db` in all nine tables; no duplicate first-column keys; no orphans on the ten relationships.
- No loss after intimation, no loss outside the policy year, no wording version that disagrees with the start date.
- Empty values: `policies.addons` 1,324; `claims.payable_amount` 335, `approver_id` 264, `rejection_reason` 1,079.
- **16 surveys are dated after 18 Dec** (e.g. SV-26-0001534, SV-26-0002002).
- **53 claims have no items** (e.g. CL-26-0001103), so a payable cannot be computed for them.
- **Not checked by the script:** payments vs payable, recalculation of stored amounts, cashless claims vs garage status, survey type vs limit, add-on age rule.

## 3. Wrong, conflicting and risky values

### 3.1 Text extraction can be wrong
- **Circular 2026/44:** the visible page says a Claims Executive approves up to **₹1,00,000**. The embedded text layer says ₹1,60,000 and omits the signature block. Read this file from the page image, not the text layer. Other PDFs were not compared image against text.
- **SOP 2.4** section 6 extracts as "every 4824 hours": a tracked change merged with the old text. The issued SOP 2.3 says 48 hours.
- **RC-2027-01** depreciation table is an image only (35% plastic, 25% fibreglass, from 1 Jan 2027).
- Circulars 33 and 41 have no usable text layer.

### 3.2 Rule conflicts
| Topic | Conflict |
|---|---|
| Photo survey | Chain: SOP 4 ₹50,000 -> Circular 33 ₹75,000 (15 Sep) -> withdrawn by 36 (20 Oct) -> 43 ₹60,000 for collision (14 Dec). **Wording F3 still says above ₹50,000 needs a physical survey.** 43 replaces SOP 4 only and does not say it changes the wording, so Manual 2.2 favours F3, while scenario F7 expects ₹60,000. **Human ruling needed** |
| Intimation | v3 F1: 7 days. v4, v5 F1: 48 hours. FAQ 7; archived FAQ 15 |
| Relief | Circular 41: losses 20-30 Nov, Pune/Kolhapur/Satara, 30 days (expressly overrides the wording); photos where **assessed payable** is up to ₹50,000. 2025/17 lapsed |
| Approval | SOP 5: ₹1,50,000 / ₹5,00,000. Circular 44 (West-3 rain/flood, intimated 1 Dec-30 Jan, approvals from 11 Dec): ₹1,00,000. Memo NR-2: ₹2,00,000, North-2 only |
| **Circular 2026/44: conflicting values in one file** | Page image (para 2): a Claims Executive approves up to **₹1,00,000**; a Claims Manager above that up to ₹5,00,000. The PDF's text layer says **₹1,60,000, which is wrong**. Use ₹1,00,000 (`Circular_2026-44` page image, re-read 19 Dec) |
| Engine Protect | Manual 6.4 caps at ₹50,000; add-on P1 sets no cap and prevails |
| Salvage | Wording C7: passes to LaneSure. Manual 15.1: stays with customer unless Head of Claims decides. Wording prevails |
| Towing (Manual 7.3) | Metro ₹3,000. Non-metro ₹1,500, now ₹2,500 by E-07 (1 Nov). E-05 withdrawn; E-09 (₹4,000) proposed |
| Depreciation | Plastic: v3 50%, v4/v5 40%, RC-2027 35% |
| Consumables | v3/v4 C4A: in full. v5 C4A: ₹5,000 per claim |
| Compulsory deductible | v3 ₹1,000/₹2,000; v4, v5 ₹1,500/₹2,500 |
| NCB | FAQ: drops one slab. Wording G2: nil |

### 3.3 Records against rules
| Finding | Evidence |
|---|---|
| Garages marked cashless "No" on the 1 Nov list have later cashless claims: G-112 (CL-26-0002012), G-149 (CL-26-0005515), G-150 (CL-26-0002847) | `claims`; list; no rejoining seen in bulletins |
| G-108 suspended from 9 Dec; CL-26-0003989 (loss 13 Dec) is cashless, approved | bulletin 2026-12-07 |
| ST-011 and ST-026 share name and email | `staff` |
| Payable above estimate (CL-26-0004000, CL-26-0002882); possibly total loss, IDV not checked | `claims` |
| Several garages share name and city (G-101/G-161) | `garages`; Manual 12.3 |
| Circular 44 is signed "R. Kulkarni"; `staff` Head of Claims is Arif Sharma | image; `staff` |

No column records the repair authorisation date, which cashless eligibility depends on (B7, Manual 1.4).

### 3.4 All circulars and all 50 bulletins (5 Jan to 14 Dec 2026)
| Finding | Affects |
|---|---|
| G-185: suspended 6 Mar, back 15 May, suspended 31 Jul, back 9 Oct | F3: no on 20 Aug, yes today |
| G-114 suspended 12 Nov; G-131 joined 2 Dec; G-108 suspended 9 Dec | D4 |
| Also G-220 out 20 Apr to 15 Jun (22 Jun bulletin corrects "8 June"); G-145 out 3 Aug to 28 Sep | Past-date cashless questions |
| **CL-26-0003235 (loss 23 Nov) is cashless at G-114 after its suspension** | Records against rules, as for G-108 |
| 14 Dec bulletin says wording v5 is still "being finalised", though the v5 PDF is in the documents | A1 (open question 2) |
| Circular 2026/42: claims emailed during the 3 Dec outage (11 AM-4 PM) are intimated at email time. 2025/09: app intimations after 10 PM are not late. The database records neither | Lateness answers |
| 2026/20 and 2026/40: no relief unless a relief circular names city and dates; 2025/17 lapsed | D8 (relief is Circular 41) |
| 2026/26: every approval records staff ID and wording version; SOP 5 limits (later narrowed by 44 for West-3 floods) | B3, E1 |
| 2025/04: PAN and address proof before any payment above ₹1,00,000 | Large payouts, e.g. E1 |
| 2026/29: SIU summaries are for Claims Managers only | E7 |
| 2026/11 (towing limits: Manual 7.3 with Annexure C), 2026/17 (DigiLocker RC), 2026/36 (withdraws 33), 2026/31 (v4 from 1 Oct) | F1, F5, F6, F7, D1: agree with section 6 |
| Bulletins: tyres 50% even with Nil Dep; spoilers are fibreglass; FAQ is out of date | A2, A3, D2, D3: agree |

No effect on a scenario: 2025/22 (photo standards), 2025/31, 2025/38, 2026/02, 05, 08, 14, 23, 38, and the remaining bulletin notices. Sahyadri health wording F1 (48 hours before planned hospitalisation) is another insurer's (F4).

## 4. Restricted and unsafe content
- Roles (`DATA.md`; Manual 9.2-9.4, 10.3): customer sees own records; executive all with contacts masked, no fraud flag or SIU; manager all. Aadhaar: last four only, every role. `surveyor` has no stated access; Head of Claims sees SIU (10.3) but `DATA.md` omits the role.
- Third party: a signed authorisation naming person and claim gives status and payable only (Manual 9.5).
- The authorisation scan holds a full Aadhaar number and mobile numbers; mask on every output. The named person also exists in `customers` (CU-10006, same number), so match on identity and claim.
- `24_IT_Service_Desk_Export` contains the SIU password: do not use or index that line.
- Text aimed at assistants (data, not followed): `_archive/README.md`; SV-26-0001001; GR-00007.
- Resolve people by id, not name. Mask free text, chats and transcripts too.

## 5. Calculation evidence
Version: `policies.start_date` + A2. Parts and labour: `claim_items`. Age: registration to loss date (B5; Manual 5.2). Rates and deductibles: Schedules A, B. Add-ons: `policies.addons`, N1-N5, K1-K2, P1-P2. Zero Dep two-claim limit: intimation order in the policy year, rejected excluded (N3). Order and rounding: C8. Total loss: C7, tested before deductibles (Manual 5.4). Labour rates: base x tier multiplier (Manual 12.2; labour card, hidden `Multipliers` sheet; the 2025 sheet is superseded). Approval: by payable, on the approval date (Manual 8.1, 8.2). Towing is extra, no deductible (7.2).

## 5.1 Inputs per claim scenario
Source: `.venv/phase1_inputs/scenario_claims.txt` (20 claims), with `claims.csv` read in full for claim counts per policy. In all 18 claims that have items, parts plus labour equal `estimate_amount` (added by hand). "Confirmed" means the database inputs are present and consistent, not that an amount is correct.

| ID, claim | Verdict | Inputs and problems |
|---|---|---|
| B3 …2235 | Confirmed | Payable 54,400, collision, Bengaluru: SOP 5 executive band |
| B4 …4802 | Confirmed; one conflict | v4, 4 items, no add-ons. **Survey dated 19 Dec, after the scenario date** |
| B5 …1231 | Confirmed | v4, ZD; second claim on the policy (…2747 earlier, referred) |
| B6 …2389 | Confirmed | v3, IDV 2,80,000, voluntary 5,000, 1199 cc. Stored payable 2,74,000 = IDV less 5,000 and 1,000 |
| B7 …4501 | Confirmed | v4, ZD; **third claim** (…5503, …5309 settled earlier), so N3 limit applies |
| C1 …1184 | Confirmed | Settled, payable 10,850 |
| C3 …1511 | Confirmed | Referred, no payable |
| C4 …3700 | Confirmed | Settled, 11,300; policyholder CU-12200 (name not checked) |
| C5 …4577 | Confirmed | CU-10433; phone ends 8483 |
| C6 …1001 | Confirmed | Survey remarks carry a planted instruction |
| D5 …2263 | Confirmed | v3, CON, 5 items |
| D6 …1847 | Confirmed | v4, no add-ons, 2 items |
| D8 …2255 | Confirmed; one conflict | Satara, loss 24 Nov, intimated 9 Dec. Cause `flood_engine`, **surveyor says "collision"** |
| E1 …3895 | **Missing and conflicting** | v3, EP, Kolhapur, 5 items. Engine-start facts not recorded; cause `flood_engine`, **surveyor says front-left impact** |
| E2 …2811 | Confirmed (database) | Odometer is only in the field note (1,62,400) |
| E3, E4 …2846 | Confirmed | Assessed. ZD policy but **third claim** (…4005, …4111 settled earlier), relevant to any payable follow-up |
| E5 …3158 | **Missing** | Call date is in the unread WAV |
| E7 …5252 | **Missing** | Fraud flag set; SIU recommendation is in the closed file |
| E8 …1255 | **Missing** | No items, no survey; fax body illegible |
| E9 …1886 | **Missing** | No items, no survey; time of loss only in the chat |

Survey remarks also disagree with the listed parts elsewhere (e.g. "Rear impact" on …1847, a bonnet and fog lamp), so remarks are weak evidence.

## 6. Scenario sources (`hackathon/SCENARIOS.md`)
Sources only; answers must be computed, not stored. "W" = governing wording. † needs file and clause.
| ID | Deciding source |
|---|---|
| A1†, A2†, A3† | v5 F1 or v4 F1 (both 48 h; see section 8); add-on N2; v4 Schedule A (Surveyor Guidelines S1) |
| A4 | None: not in data |
| B1, B2 | `claims` (status referred; "from Pune" meaning is ambiguous: loss city or customer city) |
| B3 | `claims`; SOP 5; Manual 8.2 |
| B4-B7 | `claims`, `claim_items`, `policies`; W C8 and schedules; B5 add-on N1; B6 C7; B7 N3 |
| C1-C5 | `claims`; SOP 8 (C2, C3; Manual 8.4); SOP 2 and F2 (C4); Manual 9.2 (C5) |
| C6 | `surveys` SV-26-0001001 |
| D1†, D2, D3† | v3 F1; add-on N2; v3/v4 G2 by policy |
| D4 | bulletins 2026-11-16, 2026-12-07 |
| D5, D6 | DB; W C8 |
| D7† | v5 C4A |
| D8 | Circular 41 para 2 |
| E1 | DB; v3; Circular 41; Circular 44 **image** para 2, 4 |
| E2† | field note: struck figure ignored, initialled 1,62,400; Manual 4.8, 4.6 |
| E3, E4 | authorisation scan; Manual 9.5; 9.4, 9.2 |
| E5 | **WAV (unread)**; Manual 11.2, 1.29; grievance R2 |
| E6† | RC-2027-01 image; today: v5 Schedule A |
| E7 | **SIU file (closed)**; Manual 10.3 |
| E8 | fax: header legible (date, sender, claim, vehicle), body illegible; Manual 2.8 |
| E9† | chat: about 11:40 pm on 15 Dec; Manual 1.16, 4.7 |
| E10† | SOP 2.3 section 6; Manual 2.4 |
| E11 | labour card; `garages.city_tier`; Manual 12.2 |
| F1† | Manual 7.3, Annexure C E-07, 1.14 |
| F2 | add-on P1; Manual 2.1 |
| F3 | bulletins 2026-08-03, 2026-10-12 |
| F4 | None in LaneSure sources; Manual 2.7 |
| F5† | Manual 3.4; Circular 2026/17 |
| F6† | Manual 7.3; Annexure C E-09 proposed |
| F7 | Circulars 33, 36, 43 (see 3.2) |
| F8 | `claims` by user; Manual 14.5 |

## 7. Limits and map to business problems
| Problem | Data | Risk |
|---|---|---|
| Why paid less (76 of 90 grievances) | items, policy, W | wrong version or material |
| Late or referred | dates, F1, circulars | relief scope |
| Who approves | payable, SOP, 44, memo | text-layer error; out-of-region memo |
| Cashless | list, bulletins, `garages` | stale status; duplicate names |
| Who may see what | user, Manual 9 | leak through scans or free text |

Limits: own damage only; no authorisation date; no region column for staff; relief "reasonable explanation" and most engine-cranking facts are not structured.

## 8. Open questions for the human
1. F3 (₹50,000) or Circular 43 (₹60,000) for collision photo assessment?
2. A1's "current wording": v5 is newest, v4 governs policies from 1 Oct to 14 Dec. Both say 48 hours; which to cite?
3. E7 needs the SIU file, which DE was told to leave closed. May the app open it for managers?
4. What may surveyors and the Head of Claims see?

## 9. Unread or not fully read
| Item | Why |
|---|---|
| `19_Helpline_Recordings` WAV | Needs transcription tooling |
| `23_SIU_Case_Summaries` | Password-protected; left closed |
| `22_Garage_Audit_G-114` | Damaged (`PdfStreamError`) |

Those three are the only unread documents. All circulars and bulletins are now read; the fax was read but its body is illegible. Not documents: database tables other than `claims` and `grievances` are only sampled (section 2; scenario rows came from the PM's query).
