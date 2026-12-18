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
