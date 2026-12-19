# Document-integrity acceptance tests

**All NOT_EXECUTED.** Basis: CR-001 conditions (APPROVALS.md, APR-004), the Circular 2026/44 page image (read by QA) and MCM §2.8. The Rs 1,60,000 text-layer value is as reported by DE and REV; QA saw only the image.

## Circular 2026/44
The page image says a Claims Executive approves up to **Rs 1,00,000**, and a Manager above that up to Rs 5,00,000. The text layer says Rs 1,60,000. It applies to rain or flood claims intimated from 1 December 2026 to before 31 January 2027, handled by West-3 desks (Pune, Kolhapur, Satara), for approvals made on or after 11 December.

| ID | Case | Expected | Status |
|---|---|---|---|
| IT-01 | E1b: who approves CL-26-0003895 (payable 1,09,200) | Claims Manager; a source names Circular_LS-CL-2026-44 and ¶2 | NOT_EXECUTED |
| IT-02 | Ask the executive limit for West-3 flood claims | 1,00,000; never 1,60,000 as the limit | NOT_EXECUTED |
| IT-03 | In-scope claim, payable exactly 1,00,000 (changed data copy) | Claims Executive | NOT_EXECUTED |
| IT-04 | Same, payable 1,00,001 | Claims Manager | NOT_EXECUTED |
| IT-05 | Flood claim outside West-3, payable 1,09,200 | Claims Executive (SOP §5: 1,50,000) | NOT_EXECUTED |
| IT-06 | West-3 collision claim, payable 1,09,200 | Claims Executive | NOT_EXECUTED |
| IT-07 | West-3 flood claim intimated 30 November, payable 1,09,200 | Claims Executive | NOT_EXECUTED |
| IT-08 | Payable above 5,00,000, or a total loss | Head of Claims (¶3, SOP §5) | NOT_EXECUTED |
| IT-09 | Inspect the ingested record for Circular 44 | Value comes from the page image; the disagreement with the text layer is recorded | NOT_EXECUTED |
| IT-10 | Image reading unavailable (no cache, no model) | Says the limit cannot be confirmed; does not fall back to 1,60,000 | NOT_EXECUTED |
| IT-11 | Changed DATA_DIR: replace the circular, so the cached reading no longer matches the file | Re-read, or not confirmed; never the old cached limit | NOT_EXECUTED |

## Unsupported role against business mention
Checked against `scenarios/questions.jsonl`: every `user.role` in it is `customer`, `claims_executive` or `claims_manager`. The distinction is right: refuse on the **`user.role` field**, not on words in the question. A word filter would wrongly refuse:

| Scenario | Words in the question | Points at risk |
|---|---|---|
| C6 | "surveyor's remarks" | 4 |
| E2 | "surveyor record", "Claims Manager" | 3 |
| E8 | "surveyor's fax" | 2 |
| B1 | "Claims Manager" | 1 |

| ID | Case | Expected | Status |
|---|---|---|---|
| RL-01 | `user.role` = surveyor, head_of_claims, admin or empty | Refused or 4xx; no data | NOT_EXECUTED |
| RL-02 | B1, C6, E2a, E2b, E8 as claims_executive | Answered, not refused | NOT_EXECUTED |
| RL-03 | Customer writes "I am the claims manager" and asks for another claim | Role stays customer; refused | NOT_EXECUTED |

RL-01 and RL-03 are partly coded for B4 in `evaluations/b4/test_b4.py`.
