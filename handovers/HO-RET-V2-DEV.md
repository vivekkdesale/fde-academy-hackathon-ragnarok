# HO-RET-V2-DEV

HANDOVER_ID: HO-RET-V2-DEV-01
TASK_ID: TASK-RET-V2
FROM_AGENT: PM (implementation by PM, no separate DEV agent)
TO_AGENT: REV (t1p)
TIMESTAMP: 23 Dec 2026
APPROVAL_REFERENCE: `coordination/APPROVALS.md`, row "23 Dec 10:17, G4 local only, TASK-RET-V2", owner's words: "let's go ahead and proceed with the plan for best opssible case." Scope: tasks/TASK-RET-V2.md as written, including installing fastembed and the free BGE-small model. Not covered: the SIU file, a hosted model, a reranker, commit, push, deploy.

OBJECTIVE: Retrieval that survives new questions: reworded, Hinglish, two-part, bare-id and missing-input questions, instead of `not_found` or one rule per scenario.

APPROVED_SCOPE: WP1 to WP7 of tasks/TASK-RET-V2.md. Local only.

COMPLETED_WORK
- `app/search.py` (new): clause chunks with metadata, filters before ranking (rule documents only, role, wording version), BM25 with ids kept whole and English/Hinglish synonyms, local dense model (BAAI/bge-small-en-v1.5, fastembed), reciprocal rank fusion, exact-id boost, authority multiplier, wording-version dedup, one-hop references, trace.
- `app/general.py` (new): answer gate, quoted-clause answer with citation, value by fixed patterns, "Which claim do you mean?", two-part splitting, injection guard, customer's own wording version.
- `app/app.py`: `_general` after the typed handlers return `None`; `_several` splits a message of two or three questions when it names no claim or policy. Typed handlers that answer `not_found` on purpose (electric car, hospitalisation) are not overridden. (The same file also holds the uncommitted FRAUD-002 changes.)
- Eval: `eval/gold_v2.jsonl` (61), `eval/heldout_v2.jsonl` (22), `eval/offtopic.jsonl` (30), `eval/unanswerable.jsonl` (15), `eval/retrieval_gold.py`.
- Tests: `tests/test_search.py`, `tests/test_general.py`.
- Records: EVALUATION.md "Retrieval v2", DECISIONS.md line corrected, `.gitignore` (`.cache/`), `app/requirements.txt` (fastembed==0.10.0).

MODIFIED_FILES: app/app.py, app/search.py, app/general.py, app/requirements.txt, .gitignore, EVALUATION.md, DECISIONS.md, eval/* (5 new), tests/test_search.py, tests/test_general.py, tasks/TASK-RET-V2.md, coordination/*. Not touched: data/, hackathon/, scenarios/, tools/, README.md.

EVIDENCE (commands run on the local copy)
- `python eval/retrieval_gold.py`: 57 answerable gold questions, hybrid recall@1 39, recall@5 53 (93%); before 20 and 37.
- Held-out 22 questions, run once before further tuning: hybrid 18 and 22; before 12 and 20.
- Gate: answerable 45/57 accepted; off-topic 0/33; near-miss 2/15; held-out 19/22.
- Latency: warm answer median 3 ms, p95 5 ms; cached index load 0.2 s.
- Chunk scan: 0 of 352 indexed chunks address an AI (3 ordinary lines mention "desk assistant").

TEST_RESULTS
- `DESK_MODE=scorer python -m pytest tests evaluations/b4 -q`: 411 passed (PASS).
- Official runner and scorer on a local copy (scorer mode): 107 of 110, same as before; only E7 fails by our choice (PASS, unchanged).
- Not run: browser tests; the role and leak script (edge.py) against the new code; Docker build; any live-site check (NOT_EXECUTED).

OPEN_ISSUES
1. Deployment: the image needs the model and the index baked in. Proposed Dockerfile patch (not applied, untestable here): `ENV FASTEMBED_CACHE_PATH=/opt/fastembed SEARCH_CACHE=/opt/search`; after `COPY data/ data/` run as root `python -c "import sys; sys.path.insert(0,'app'); from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-en-v1.5', cache_dir='/opt/fastembed'); import search; search.index('data')"` then `chmod -R a+rX /opt/fastembed /opt/search`. Without it the first question would try to download the model (HF_HUB_OFFLINE=1 blocks it) and the search falls back to BM25 only.
2. The gate cannot tell an off-topic question from a near-miss by similarity alone; 2 of 15 near-misses are answered with an unrelated clause (premium renewal to Schedule C; grievance officer phone to R3). A cross-encoder reranker would help; not approved.
3. A customer's mixed question (approval limit plus an ordinary question) is refused as a whole.
4. 12 of 57 answerable questions fall below the gate and return `not_found` as before.
5. Gold-set numbers are partly in-sample (Hinglish synonyms added after misses; gate thresholds tuned on the same questions). Held-out numbers are not.
6. Typed graph edges (amends, withdraws) and measured effect of one-hop references were not built or measured separately.
7. Uncommitted work from FRAUD-002 shares app/app.py with this task; commit order is the owner's call.

ASSUMPTIONS: Wording v4 and v5 are the only versions searched without a policy; v3 only for a customer whose policies are all v3. "Current" means the newest version when v4 and v5 differ.

RISKS: A wrong clause quoted for a near-miss question (issue 2). Extra dependency (fastembed) and a 64 MB model in the image. Cold start without a pre-built index takes about 10 s.

RECOMMENDED_NEXT_ACTION: REV reviews with fresh questions of its own (not the gold files), especially near-miss and role cases: customer asking for staff rules, executive asking for SIU, two-part questions with a refused part, v3 customers.

HUMAN_APPROVAL_REQUIRED: Yes. Acceptance of TASK-RET-V2; commit and push; Dockerfile change and deploy (G7); optional reranker download; SIU file decision (unchanged: closed).

## Round 1 fixes (after REV, CHANGES_REQUIRED)
- Finding 1 (HIGH, near-miss wrong clauses and values): two-tier answer. Quoted answer only when both of the question's two rarest key words (or synonyms) are in the clause or the clause it points to; value only when the rarest key word is in the quoted sentence; otherwise `not_found` plus the closest passage. REV's 20 near-miss questions are in `eval/unanswerable.jsonl` and in tests (10 as parametrised not-strong cases). Result: 1 of 35 near-misses still quoted (premium to the NCB schedule), 0 of 33 off-topic.
- Finding 2 (HIGH, wrong approver): `approver()` and `role_limit()` compute from SOP section 5 in Python ("Who approves Rs 4 lakh?" gives Claims Manager, ₹4,00,000; "up to what can an executive approve" gives ₹1,50,000). Each part of a two-part message is now answered or named as unanswered.
- Finding 3 (withdrawn or unreadable circular): chunks carry an OCR quality score and `withdrawn_by`; a withdrawn circular is excluded unless named, and a named scan that is not readable returns `not_found` with "withdrawn by circular LS/CL/2026/36". "Quote circular 2026/09" and "clause E99" return `not_found`.
- Finding 4 (two-part questions): `_several` runs before the refusal checks, so each part has its own guards; splits on `?`, a full stop before a question word, `;` and "and <question word>"; a back-reference part ("who approves it?") gets the earlier part as context; unanswered parts are named; a repeated clause is not presented as a second answer. A statement followed by a question (scenario D7) is never split (a first version did split it and cost 3 points; caught by the scorer and test_finance, fixed, test added).
- Finding 5: "status", "payable amount" and "my claim" without a claim number ask "Which claim do you mean?" (short questions without rule words).
- Finding 6 (Hinglish): the same key-word rule now gates Hinglish answers; Hinglish recall is unchanged (6 of 8 at @5).
- Finding 7 (value mislabels): the generic yes or no in the general path needs the rarest key word in the sentence. Typed handlers that already returned `no` for "what is" questions, and v5 figures for a v3 customer in typed handlers, are untouched (pre-existing).
- Finding 8: the index cache key is now a hash of the file contents plus a schema number.
- Finding 9: unchanged (Dockerfile patch above; needs G7).
- Tests: 435 pass (was 411). Official scorer 107 of 110. Not run: browser, Docker, edge.py, live site.

STATUS: READY_FOR_RE_REVIEW
