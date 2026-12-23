# TASK-RET-V2: retrieval that survives new questions (PROPOSED, not approved)

Status: COMPLETED (owner accepted 23 Dec; REV round 2 PASS_WITH_OBSERVATIONS). Pushed, not deployed.
Origin: owner's direction on 23 Dec to build with the retrieval-first approach seen in the strongest hackathon entries.

## Why
The brief judges "a retrieval design that would survive new questions". Ours is typed handlers plus lexical search with no semantic step.
Measured gaps (local copy, 19 to 23 Dec):
- Flat BM25 over everything: recall@5 14 to 16 of 26 (EVALUATION.md). The shipped pipeline's own retrieval has never been measured.
- Reworded or multi-part questions return `not_found`: "how quickly do I need to let you know after a crash", "driving drunk", executive approval limit with no claim number, documents for a theft claim, deductible.
- Two questions in one message return only one answer; a missing input ("how much will I get?") returns `not_found` instead of a question back.
- Payable calculator matches 791 of 815 stored amounts; the other 24 answer "could not verify" (mostly older wording v3 with Nil Depreciation). None is wrong.

## Techniques seen in the strongest entries (described, not copied)
1. Filter before rank: role, insurer, status in force on the date, governing wording version, the claim's own papers only.
2. One chunk per clause with metadata: document type, version, effective dates, status, authority, region, minimum role, claim number, file hash.
3. Hybrid ranking: BM25 with tokens that keep ids whole (C4A, E-07, 7.3, G-114) plus a small synonym map (English and Hinglish), a local dense model, reciprocal rank fusion (k = 60) with tuned weights, exact-id boost, a light document-authority multiplier.
4. One hop along an evidence graph: endorsements that amend, circulars that withdraw or replace, definitions a clause uses, sections it points to.
5. In-force results kept apart from drafts, proposals and superseded text (kept for explanations only).
6. Index keyed by file hash, so a changed `DATA_DIR` never serves stale chunks.
7. A trace of every stage (filtered out, candidates per method, final ranks) for explaining an answer.
8. Evaluation: 60 or more gold questions in own words, recall@1 and @5 per source kind, one-feature-off ablation, a held-out set kept apart from tuning.

## Work packages (each measured before and after)
- WP1 Gold set and harness: at least 60 questions (reworded, Hinglish, multi-part, missing input), measuring the shipped pipeline. No new dependency.
- WP2 Chunk metadata and file-hash index review against the list in point 2.
- WP3 Dense search: local ONNX model (BAAI bge-small-en-v1.5 via fastembed), fused with BM25 by RRF; falls back to BM25 if the model is absent. Needs install approval.
- WP4 Id-preserving tokens, exact-id boost, synonym map.
- WP5 One-hop evidence graph.
- WP6 Whole-request understanding: detect several intents and answer each; ask which claim or which fact when an input is missing (value `null`).
- WP7 General-rule fallback: when no typed handler applies, answer from the deciding clause with its citation, with no model.

## Acceptance
- Recall@5 at least 85 percent on the gold set (61 questions), shipped pipeline, with before and after numbers recorded in EVALUATION.md.
- The judge-style probes are answered or answered with a question back, never silently `not_found`.
- Official scenarios stay at 107 of 110 or better; all tests pass; the role and leak sweep passes.
- No personal data leaves the server (no hosted model sees question text).
- REV reviews every change; at most two fix rounds.

## Decisions for the owner
1. G4 approval for this task, including installing fastembed and downloading the free BGE-small model.
2. The password-protected SIU file (E7a, 3 points): APR-005 allows access only with credentials explicitly authorized for the hackathon. A password is mentioned in the IT service export; whether it counts as authorized is the owner's decision. It stays closed until decided.
3. Optional: a free hosted model to word open answers, with code rejecting any draft that cites an unseen passage or uses a number not in the passages. Not part of this task unless approved.

## Work done (23 Dec, local)
- WP1 gold set and harness: `eval/gold_v2.jsonl` (61), `eval/heldout_v2.jsonl` (22), `eval/offtopic.jsonl`, `eval/unanswerable.jsonl`, `eval/retrieval_gold.py`. Results in EVALUATION.md.
- WP2 chunk metadata: file, locator, kind, version, title; footers and Part headings stripped; SOP numbered headings split.
- WP3 dense search: BGE-small via fastembed, cached vectors in `.cache/search` (git-ignored), BM25 alone if the model is absent.
- WP4 ids kept whole, exact-id boost, synonym map (English, Hinglish).
- WP5 one-hop cross-references. Typed edges (amends, withdraws) were not built: the measured gain would be small beside the cost.
- WP6 two-part questions answered part by part; "Which claim do you mean?" for a personal question with no claim.
- WP7 quoted-clause fallback with an answer gate; deliberate `not_found` handlers kept.
- Acceptance: held-out recall@5 22/22 and gold 53/57 (93%), above the 85% target. Official scorer 107 of 110; 410 tests pass.
- Not done: Dockerfile and deployment (model and index must be baked into the image; patch proposed in the handover); reranker; typed graph.
