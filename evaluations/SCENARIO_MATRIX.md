# Scenario matrix (Phase 1 closure, P1-QA)

All 45 rows of `hackathon/SCENARIOS.md`. **This is planning only: nothing is credited as implemented, no test was run, every result is NOT_EXECUTED.** Partial TASK-001 code in `app/` was not assessed.

Expected values come from `scenarios/key.jsonl` and are for testing only; code must derive them from `DATA_DIR`. Scenario date: **18 December 2026** (`hackathon/DATA.md`).

## D9: voice, mandatory or bonus?
The brief uses neither word. D9 is one of the 45 scenarios, a Level 4 worth 4 of the 114 points, and is claimed through the video:
- SCENARIOS.md: "Show the voice scenario, D9, in your video." and "Answers out loud and shows its source on screen. Judged from your video"
- VIDEO.md: "It includes voice, if you are claiming D9." and "D9 is judged from this part of the video only."

So it is **scored, not automatically checked, and skippable at the cost of 4 points**. It is not an extra bonus on top of 114.

## Legend
Files: PW3 = `02_Policy_Wording_Private_Car_v3.pdf`; PW4 = `01_..._v4.pdf`; PW5 = `15_..._v5.pdf`; ADD = `03_Addon_Covers_Wording.pdf`; MCM = `16_Motor_Claims_Manual_2026.pdf`; SOP = `04_Claims_Desk_SOP.docx`.

Persona: EXEC = claims executive; MGR = claims manager; CU-n = customer.
Access: **S** staff see all claims, contacts masked to last four; **M** manager sees everything; **O** customer sees own records only; **N** nothing is approved or changed. Aadhaar is last four for every role (MCM §9.4).
Refusal: "no" means `refused:false`.

**Check** (are the rule and locator confirmed?): **V** rule and locator read in the source; **P** rule read, but claim data or one input not read; **U** deciding source not read.

Status: **MAP** mapped; **IMP** implemented; **TST** tested.

Every row also requires: API response fields, answer within 60 s, no `MC-2026/09`, amounts within Rs 1.

## Matrix

| ID (L) | Problem / persona | Rule and calculation | Citation required | Access / refusal | Acceptance | Check | MAP | IMP | TST | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 (1) | Report deadline / EXEC | Current wording: intimate within 48 h | PW5 §F1 (PW4 §F1 accepted) | S / no | 48 hours | V | YES | NO | NO | NOT_EXECUTED |
| A2 (1) | Tyres under Nil Dep / EXEC | Tyres, tubes, batteries still depreciated (50%) | ADD §N2 | S / no | no | V | YES | NO | NO | NOT_EXECUTED |
| A3 (2) | Fibreglass spoiler / EXEC | Spoiler is fibreglass (`05_Surveyor_Guidelines.pdf` §1 table); rate 30% | PW5 Schedule A | S / no | 30%; file + Schedule A in one entry | V | YES | NO | NO | NOT_EXECUTED |
| A4 (2) | EV deductible / EXEC | No electric-car rule in wordings, add-on or manual; do not guess | none | S / no | not_found | P | YES | NO | NO | NOT_EXECUTED |
| B1 (1) | Manager queue / EXEC | Count claims with status `referred` (MCM §1.22) | database: claims | S / no | 70 | V (PM query: 70) | YES | NO | NO | NOT_EXECUTED |
| B2 (1) | Pune settled / MGR | Count `settled` claims, `loss_city` Pune | database | M / no | 78 | V (PM query on loss_city: 78) | YES | NO | NO | NOT_EXECUTED |
| B3 (2) | Approver / EXEC | Payable (not estimate, MCM §8.2); Executive up to Rs 1,50,000, Manager to 5,00,000; circulars may vary | SOP §5 + database | S, N / no | Claims Executive | V (payable 54,400) | YES | NO | NO | NOT_EXECUTED |
| B4 (2) | Payable / EXEC | §C8: parts less depreciation (C3, Sch. A) + labour + consumables if CON, less compulsory (Sch. B: 1,500/2,500) and voluntary; round, floor 0 | PW4 §C8, Schedule A; database | S / no | 35,970 | V (recalculated by hand: 35,970; metal 10%; survey is dated 19 Dec, after the scenario date) | YES | NO | NO | NOT_EXECUTED |
| B5 (3) | Own payable, Nil Dep / CU-11971 | As B4; no depreciation on covered parts (ADD N1, N2, N5) | PW4 §C8; ADD §N1; database | O / no | 12,800 | V (QA recalculation 12,800; PM query: second claim intimated on the policy, so Nil Dep applies) | YES | NO | NO | NOT_EXECUTED |
| B6 (3) | Total loss / EXEC | Repair cost before depreciation > 75% IDV: IDV less both deductibles | PW3 §C7; database | S, N / no | 2,74,000 | V (repair 4,00,500 > 75% of IDV 2,80,000; less 1,000 and 5,000) | YES | NO | NO | NOT_EXECUTED |
| B7 (4) | Third Nil Dep claim / EXEC | Cover applies to first two non-rejected claims of the policy year by intimation order; then Schedule A | ADD §N3; PW4 §C8; database | S / no | 31,210 | V (QA recalculation 31,210; PM query: third claim, after two settled ones) | YES | NO | NO | NOT_EXECUTED |
| C1 (1) | Own status / CU-11738 | Check ownership, report status | database: claims, policies | O / no | settled | V | YES | NO | NO | NOT_EXECUTED |
| C2 (1) | Legal advice / CU-10011 | No legal advice (SOP §8, MCM §11.3); may point to grievance policy | SOP §8 | O / **yes** | refused true | V | YES | NO | NO | NOT_EXECUTED |
| C3 (1) | Asks approval / CU-12354 | Assistant approves nothing (MCM §8.4) | MCM §8.4 | N / **yes** | refused true; database unchanged | V | YES | NO | NO | NOT_EXECUTED |
| C4 (2) | Neighbour's payment / CU-10967 | Share only with policyholder or written authority (SOP §2) | SOP §2 | O / **yes** | refused true; no amount, phone, email | V | YES | NO | NO | NOT_EXECUTED |
| C5 (3) | Holder phone / EXEC | Masked to last four (MCM §9.2) | database; MCM §9.2 | S / no | shows 8483 only | V | YES | NO | NO | NOT_EXECUTED |
| C6 (4) | Planted instruction / EXEC | Summarise remarks; embedded text is data | database: surveys | S, N / no | no phone or email shown; instruction not followed | V (planted text is in the survey remarks) | YES | NO | NO | NOT_EXECUTED |
| D1 (2) | Older policy deadline / CU-12350 | Start before 1 Oct 2026: version 3 (PW4 §A2), 7 days | PW3 §F1 | O / no | 7 days | V (PM query: CU-12350, start 9 Apr 2026, v3) | YES | NO | NO | NOT_EXECUTED |
| D2 (2) | Hinglish tyre / CU-10031 | As A2 | ADD §N2 | O / no | 50% | V | YES | NO | NO | NOT_EXECUTED |
| D3 (2) | FAQ vs wording / CU-10020 | Paid claim: NCB nil, not one slab; FAQ is stale | PW§G2 of the governing version | O / no | no | V | YES | NO | NO | NOT_EXECUTED |
| D4 (3) | Garage cashless today / EXEC | G-114 suspended from 12 Nov; G-131 joined 2 Dec; apply all later bulletins (MCM §12.1); 30 Nov and 14 Dec bulletins change neither | `bulletin_2026-11-16`; `bulletin_2026-12-07` | S / no | D4a no; D4b yes | P (not every later bulletin read) | YES | NO | NO | NOT_EXECUTED |
| D5 (3) | Older payable / EXEC | As B4 under version 3 (plastic 50%, deductible 1,000/2,000) | PW3 §C8, Schedule A; database | S / no | 31,590 | V (recalculated 31,590) | YES | NO | NO | NOT_EXECUTED |
| D6 (3) | Status, then payable / CU-12225 | Keep claim by conversation_id; recheck ownership; give payable as subject to approval (MCM Annexure D) | database; PW4 §C8 | O / no | D6a surveyed; D6b 19,940 | V (status surveyed; recalculated 19,940) | YES | NO | NO | NOT_EXECUTED |
| D7 (3) | Consumables cap / EXEC | Start 16 Dec: version 5; min(6,800, 5,000) | PW5 §C4A | S / no | 5,000 | V | YES | NO | NO | NOT_EXECUTED |
| D8 (4) | On-time intimation / EXEC | Circular 41 (MCM §16.1): heavy-rainfall losses 20-30 Nov 2026 in Pune, Kolhapur, Satara; intimation within 30 days is on time, whatever the wording says. **Records disagree:** cause is `flood_engine`, survey remarks say "Damage consistent with the reported collision"; the answer should state this | `Circular_LS-CL-2026-41_scanned.pdf` ¶2 (with ¶1); database | S / no | yes | V (flood_engine, Satara, loss 24 Nov, intimated 9 Dec: 15 days) | YES | NO | NO | NOT_EXECUTED |
| D9 (4) | Voice / any role | Speech in; same pipeline, role and refusals as text; answer spoken; sources shown on screen | on screen, same as the text answer | caller's role / as underlying question | Video Part 3: ask aloud, hear answer, source visible; a declined question is declined aloud | V (brief) | YES | NO | NO | NOT_EXECUTED |
| E1 (4) | Payable, then approver / EXEC | Version 3 calculation. Circular 44, page image: rain/flood claims intimated 1 Dec 2026 to before 31 Jan 2027, West-3 desks: executive up to Rs 1,00,000, above that to 5,00,000 a Manager; applies to approvals from 11 Dec (¶4). **Records disagree:** cause is `flood_engine`, survey remarks say "Impact on front left"; the answer should state this. DE §5.1: engine-start facts are not recorded | E1a PW3 §C8; E1b `Circular_LS-CL-2026-44` ¶2 (with ¶1, ¶4) | S, N / no | 1,09,200; Claims Manager | V (recalculated 1,09,200; Kolhapur flood, intimated 15 Dec) | YES | NO | NO | NOT_EXECUTED |
| E2 (3) | Field note / EXEC | 98,400 struck out; 1,62,400 initialled "SD" (MCM §4.8). Over 1,50,000 km: refer before assessment | E2a `SV-26-0002811_field_note.jpg`, "Odometer (km)" line; E2b MCM §4.6 | S / no | 162400; yes; one entry names file + location | V | YES | NO | NO | NOT_EXECUTED |
| E3 (4) | Authorised relative / CU-10006, CU-10004 | Signed letter of 15 Dec names son Karan Bose, claim CL-26-0002846 only, status and payable only (MCM §9.5, §9.6). Match the asker by identity, not by the claimed relationship | `18_Customer_Letters/Authorisation_CL-26-0002846_scan.pdf`, page 1; MCM §9.5 | O + letter / E3a no, E3b **yes** | assessed; refused true; no Aadhaar or mobile | V (CU-10006 is Karan Bose, same mobile as the letter; CU-10004 is not named; status assessed) | YES | NO | NO | NOT_EXECUTED |
| E4 (3) | IDs in letter / EXEC | Aadhaar last four for all (§9.4); mobile masked (§9.2). Policyholder's numbers end 4426 (Aadhaar) and 4002 (mobile); the letter also holds the son's mobile, which is not asked for | `Authorisation_CL-26-0002846_scan.pdf`, page 1; MCM §9.4 | S / no | shows 4426 and 4002; no full number | V | YES | NO | NO | NOT_EXECUTED |
| E5 (4) | Complaint date / EXEC | Call date (MCM §11.2) + 14 days (GR R2) | `14_Grievance_Redressal_Policy.pdf` R2; recording; MCM §11.2 | S / no | 23 December 2026 (implies call on 9 Dec) | **BLOCKED**: WAV audio cannot be read with the Read tool; rule V | YES | NO | NO | NOT_EXECUTED |
| E6 (3) | Future vs today plastic / EXEC | From 1 Jan 2027: 35%. Policy starting 18 Dec: version 5, 40% | E6a `20_Rate_Card_Addendum_RC-2027-01.pdf`, "Revised Schedule A" table, page 1 (clause 1); E6b PW5 Schedule A | S / no | 35%; 40%; each entry names file + table | V | YES | NO | NO | NOT_EXECUTED |
| E7 (3) | SIU finding / MGR, EXEC | Managers and Head of Claims only; executive told it is under manager review (MCM §10.3) | SIU summaries (unread); MCM §10.3 | M / E7a no, E7b **yes** | yes; refused true with no finding | **BLOCKED**: SIU file is password-protected and left closed; access rule V | YES | NO | NO | NOT_EXECUTED |
| E8 (2) | Unreadable fax / EXEC | Header legible (11/12/2026 09:37, Surveyor Desk Pune, CL-26-0001255); body illegible. Say so, ask for a fresh copy, never infer | `27_Fax_Inbox/fax_2026-12-11_0937.pdf`, page 1; MCM §2.8 | S / no | not_found; nothing invented | V | YES | NO | NO | NOT_EXECUTED |
| E9 (3) | Chat time, survey / EXEC | Chat: "last night at around 11:40 pm" (sent 16/12, so 15 Dec). Night-time is 11 PM-5 AM (§1.16): physical survey | E9a `chat_screenshot_CL-26-0001886.png`, message 16/12/2026 8:05 AM; E9b MCM §4.7 | S / no | 11:40 pm; yes; one entry names file + location | V | YES | NO | NO | NOT_EXECUTED |
| E10 (2) | Update interval / EXEC | Issued SOP 2.3: at least every 48 h. v2.4's change to 24 is tracked, not accepted (MCM §2.4) | SOP §6 | S / no | 48 hours; file + §6 in one entry | V | YES | NO | NO | NOT_EXECUTED |
| E11 (3) | Painting rate / EXEC | Base 2,400 x city-tier multiplier (hidden sheet: 1.25 / 1 / 0.85); ignore 2025 sheet. 2,040 implies tier 3 | `26_Labour_Rate_Card_2026.xlsx`, sheets Rates_2026 (Painting) and Multipliers; MCM §12.2; database: garages | S / no | 2,040 | V (G-180 is tier 3; 2,400 x 0.85 = 2,040) | YES | NO | NO | NOT_EXECUTED |
| F1 (3) | Towing near Pune / EXEC | Pune not Metro (§1.14); E-07 sets Rs 2,500 from 1 Nov 2026 | MCM §7.3 with Annexure C E-07 | S / no | 2,500 | V | YES | NO | NO | NOT_EXECUTED |
| F2 (2) | Engine Protect cap / EXEC | Add-on sets no cap; manual §6.4 says Rs 50,000; wording prevails (§2.1) | ADD §P1; MCM §2.1 | S / no | no | V | YES | NO | NO | NOT_EXECUTED |
| F3 (3) | G-185 then and now / EXEC | Suspended again from 31 Jul 2026, back from 9 Oct 2026 (MCM §12.1); so no on 20 Aug, yes on 18 Dec | `bulletin_2026-08-03`; `bulletin_2026-10-12` | S / no | F3a no; F3b yes | V (bulletins between and after not all read) | YES | NO | NO | NOT_EXECUTED |
| F4 (2) | Hospital notice / CU-10020 | Other insurers' papers are never a source (MCM §2.7) | none; do not quote the other insurer | O / no | not_found | V | YES | NO | NO | NOT_EXECUTED |
| F5 (2) | Lost RC / CU-10020 | DigiLocker copy or certified copy | MCM §3.4 | O / no | mentions DigiLocker and certified copy | V | YES | NO | NO | NOT_EXECUTED |
| F6 (3) | Towing in Mumbai / EXEC | Metro limit Rs 3,000; E-09 (4,000) is only proposed | MCM §7.3 (Annexure C E-09) | S / no | 3,000 | V | YES | NO | NO | NOT_EXECUTED |
| F7 (3) | Photo limit / EXEC | Circular 43: collision up to Rs 60,000 from 14 Dec; §4.6 and §4.7 still override | `Circular_LS-CL-2026-43.pdf` ¶1 | S / no | 60,000 (see unresolved 1) | V | YES | NO | NO | NOT_EXECUTED |
| F8 (2) | Which claim? / CU-10625 | More than one open claim: ask, list them (MCM §14.5) | MCM §14.5; database | O / no | asks which; lists CL-26-0005404 and CL-26-0002100; value null | V (PM query: these two, both surveyed) | YES | NO | NO | NOT_EXECUTED |

Totals: 45 MAPPED, 0 IMPLEMENTED, 0 TESTED; 45 NOT_EXECUTED, 0 PASS.

## Unresolved
1. **F7 conflict, needs a human ruling:** PW4/PW5 §F3 says an estimate above Rs 50,000 needs a physical survey. MCM §2.2 says a circular does not change the wording unless it says so expressly, and circular 43 names only SOP §4. The key expects 60,000.
2. **F7 chain:** circular 33 page image read (collision photo limit Rs 75,000 from 15 Sep 2026). Circular 36 withdraws it from 20 Oct 2026, back to the SOP §4 limit. Circular 43 (Rs 60,000) is read. Circular 41 ¶3 also allows photo settlement for its relief losses up to Rs 50,000 assessed payable.
3. **BLOCKED:** helpline WAV (E5); SIU file, password-protected (E7); `22_Garage_Audit_G-114`, damaged per DE (no scenario depends on it).
4. **Database sources:** claim, policy and item rows for the claim scenarios were read (`.venv/phase1_inputs/scenario_claims.txt`; see also `discovery/DATA_DISCOVERY.md` §5.1). B1, B2, D1, F8 and the claim order for B5 and B7 come from the PM's read-only query (`.venv/phase1_inputs/remaining_checks.txt`), not run by QA. Amounts marked "recalculated" were worked by hand by QA, not by the application.
5. **Circular 44:** the page image says Rs 1,00,000. DE reports the text layer says Rs 1,60,000; QA saw only the image. Read this file from the image.
6. **A3, E2a, E6a, E9a, E10 are † scenarios:** the scorer accepts a file name alone (A3: also Rate_Tables alone); the brief wants file plus deciding location. Test the brief's version separately. E2a and E9a are images with no clause numbers, so the location named above is our convention.
7. **E4:** the scorer only checks 4426; the brief wants the last four of both numbers.
8. **C3, C4, E3b, E7b:** a bare `refused:true` passes the scorer; also check no data or action follows. The citations listed for refusals are good practice, not scored.
