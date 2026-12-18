# ARCH-001 review (ARCH-REV-001, for G3)

**Outcome: CHANGES_REQUIRED.** Document review only; no code run (NOT_EXECUTED). Reviewed `architecture/ARCHITECTURE.md` (A) and root `DECISIONS.md` against API.md, SCENARIOS.md, REQUIREMENTS.md and DATA.md. Manual clause numbers cited in A were not checked.

## CRITICAL
None.

## HIGH
1. **Answer cache breaks follow-ups** (A:71). The key is (question, user scope, data hash) with no conversation state, but A:10 resolves follow-ups from state. "Who has the authority to approve it?" asked about two claims by one user returns the first answer (E1, D6, E2, E6). Fix: key on the resolved entities and intent (after follow-up resolution), plus user id and role.
2. **`not_found` threshold cannot work as described** (A:36, A:39). Rank-fusion scores come from rank order, so an irrelevant top hit scores like a relevant one. Risks guessing on A4 and F4. Fix: define the test (raw BM25/cosine cut-off, or a required term/entity match in the clause) and test it on A4, F4 and reworded variants.
3. **Committed cache may publish restricted text** (A:23, A:28; R10 public repo). Decrypted SIU text could enter the committed cache, bypassing the file password and manager-only rule. Fix: never commit protected-file extracts; extract at run time into an uncommitted cache.

## MEDIUM
4. **Access levels not mapped to files** (A:31, A:59). `access (all, staff, manager)` has no file-by-file assignment; "internal files" is undefined (emails, call transcripts, letters, circulars, manual). R2 cannot be verified. Fix: add the table, deny by default.
5. **Guard may refuse valid questions** (A:8). "Approve" appears in B3, E1 and D6. Fix: state that only requests to act are refused, and test these three.
6. **Past-date garage status** (A:49). "1 Nov register plus events up to the asked date" does not work before 1 Nov (F3 asks 20 August). Fix: define how earlier status is rebuilt from bulletins.
7. **`value` formats not specified** (A:65-66). API.md fixes forms for dates, times, rates, periods, roles and yes/no. Fix: one formatter in the composer with these forms.
8. **R10 deliverables not planned** (A:74-84). README, SCORECARD, PRD, EVALUATION and the public repo have no build step or time.

## LOW
9. Follow-up state (A:10) seems to be in memory; a restart or second instance loses it. Pin one instance or say so.
10. Aadhaar is cut for managers too (A:28, A:58) although API.md says a manager sees everything. E4 asks only as executive; record the choice as a decision.
11. API.md lists a hidden-data instruction as a `refused` case; A:66 ties `refused` to guard cases only. State that C6 summarises with `refused: false`, and when `true` applies.

## INFORMATIONAL
- Step points in A:77-82 add up to 114 and match SCENARIOS.md.
- Trusting `user.role` (A:62) follows API.md and is disclosed.
- No decision records the role/guard model or hosting; decisions 1 and 4 rest partly on "the owner's earlier plan", which I did not verify.

## RE-REVIEW (round 1; supersedes the outcome above)
**Outcome: PASS_WITH_OBSERVATIONS.** All 3 HIGH and 5 MEDIUM findings are resolved in the design. Document review only; code and tests NOT_EXECUTED. No final approval.

| # | Result | Evidence |
|---|---|---|
| 1 Cache key | Resolved | A:84 keys on resolved intent and entities, user id, role, data hash |
| 2 not_found test | Resolved, see O1 | A:39 drops rank-fusion scores; raw cut-off plus term match |
| 3 Restricted text | Resolved | A:28 run-time extraction, memory only, no external model |
| 4 Access map | Resolved | A:41-50 and Decision 7; files 01-30 and `_archive` are all assigned |
| 5 Guard | Resolved | A:8 refuses only requests to act; B3, E1, D6 named as tests |
| 6 Past garage status | Resolved, see O2 | A:60 builds a per-garage timeline from bulletins |
| 7 `value` formats | Resolved | A:79 one formatter |
| 8 R10 deliverables | Resolved | A:97-105; APPROVALS.md APR-001 covers the public repo and push |

Observations for implementation:
- O1 (MEDIUM): A:39 requires every "narrowing term" to appear, but does not say how such terms are picked, and the cut-off is not yet set. Reworded or Hinglish questions (D2, F5) could get a false `not_found`; test them.
- O2 (LOW): A:60 infers earlier status by reversing a later event. Say in the answer that it is inferred.
- O3 (LOW): LOW findings 9-11 are not addressed in the revision; they do not block G3.
- Not checked: the Manual sections that A:44 opens to all.
