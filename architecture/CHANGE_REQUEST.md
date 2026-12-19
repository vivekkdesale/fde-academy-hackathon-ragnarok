# Change request CR-001 to ARCHITECTURE.md (APPROVED with conditions, APR-004; applied 19 Dec)

ARCH-001 was approved as design (APR-002). Evidence: `architecture/RULINGS.md`.

| # | Section | Change | Why |
|---|---|---|---|
| 1 | 4.4 and 5 (survey) | Circulars replace the manual and SOP, not the wording (Manual 2.2). Photo limit: apply the chain by survey-assignment date and cause, and state the F3 difference | Current precedence line would give Rs 50,000 and fail F7 |
| 2 | 5 (survey) | Circular 2026/41 para 3 tests assessed payable, not estimate | Different input |
| 3 | 1 and 6 | Name `surveyor` and `head_of_claims` as unsupported roles, refused | Makes the deny rule testable |
| 4 | Title | Replace "DRAFT for G3, not approved" with the APR-002 status | Stale |
| 5 | 2 (ingestion) | A scanned page (mostly one image, whatever the file name) is read by OCR of the image **even when it has a text layer**; the layer is never used for facts. Log a disagreement; check deciding figures against the image | Circular 2026/44: the image says the executive limit is Rs 1,00,000, its hidden text layer says Rs 1,60,000. The layer would give the wrong approver in E1b (Rs 1,09,200 needs a Claims Manager) |

Item 1 also corrects section 4.4, whose order "wording > circular" contradicts the F7 expectation for this limit.
