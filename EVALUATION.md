# Evaluation

## Scorecard

Official runner and scorer against the live URL: **107 of 110 checked points** (level 1: 7 of 7, level 2: 28 of 28, level 3: 48 of 51, level 4: 24 of 24). Voice (D9, 4 points) is judged in the video. See [SCORECARD.md](SCORECARD.md) for where it was measured.

Failing: **E7** (3 points). The answer sits in a password-protected SIU file that we do not open, so a claims manager gets `not_found`; an executive is refused.

## Retrieval

Measured apart from final answers, with 26 questions in `eval/retrieval_set.jsonl`, each naming the deciding file and a phrase in the deciding clause. 107 files give 398 chunks; 2 files could not be read.

```bash
HF_HOME=.venv/hf HF_HUB_OFFLINE=1 python eval/retrieval_eval.py
```

This is a flat BM25 search over the whole document set, a harder test than the product runs: the product first routes to the governing document and then searches inside it.

| Run | recall@1 | recall@5 |
|---|---|---|
| BM25 over everything | 4/26 | 13/26 |
| + authority metadata filter (no archive, drafts, other insurers, superseded wording, marketing, chatter) | 4/26 | 14/26 |
| + document title in each chunk (change kept in the experiment) | 5/26 | 16/26 |

By kind of source, last run:

| Source kind | questions | recall@1 | recall@5 |
|---|---|---|---|
| text PDF | 12 | 3 | 7 |
| scan | 4 | 0 | 2 |
| spreadsheet | 3 | 1 | 2 |
| image | 2 | 1 | 2 |
| word | 2 | 0 | 1 |
| audio | 1 | 0 | 1 |
| text file | 1 | 0 | 1 |
| unread | 1 | 0 | 0 |

What it tells us: flat lexical search is weak on this data, so the answers depend on routing. Embeddings or a reranker are the next thing to try; we have not measured them.

## Retrieval v2 (TASK-RET-V2): hybrid search for questions in new words

What changed: `app/search.py` filters before it ranks (role, in-force documents, one wording version), cuts every document into clauses with metadata (file, locator, kind, version), ranks them with BM25 (ids such as C4A, E-07, 7.3 kept whole; a small English and Hinglish synonym map) and a local dense model (BGE-small through fastembed, no data leaves the server), merges both rankings by reciprocal rank fusion (BM25 weight 0.5), boosts ids named in the question, applies a light document-authority multiplier, and follows one hop of explicit cross-references. `app/general.py` quotes the best clause with its citation when no typed handler answered, takes a short value only by fixed patterns, asks "Which claim do you mean?" when a personal question has no claim, and answers each part of a two-part question. No model writes an answer.

```bash
FASTEMBED_CACHE_PATH=.venv/fastembed python eval/retrieval_gold.py     # 61 questions in eval/gold_v2.jsonl (57 answerable)
```

Same 57 questions, the deciding file and clause named for each. "Before" is the earlier tokenizer with flat BM25 over the same permitted clauses.

| Search | recall@1 | recall@5 |
|---|---|---|
| before (old tokens, flat BM25) | 20/57 | 37/57 |
| BM25 + ids + synonyms + filters | 28/57 | 50/57 |
| dense model alone | 32/57 | 50/57 |
| hybrid (shipped) | 39/57 | 53/57 |

By kind, hybrid: reworded 21 and 29 of 30; Hinglish 4 and 6 of 8; multi-part 4 and 6 of 6; bare ids 6 and 6 of 6; concepts 4 and 6 of 7. Misses at 5: G06 (how many times a year zero dep works), two Hinglish questions, G57 (what a manager sees that an executive does not).

Held-out set, 22 new questions in `eval/heldout_v2.jsonl`, written after the design was fixed and run once, before any further change:

| Search | recall@1 | recall@5 |
|---|---|---|
| before | 12/22 | 20/22 |
| BM25 + ids + synonyms + filters | 15/22 | 21/22 |
| dense model alone | 14/22 | 22/22 |
| hybrid (shipped) | 18/22 | 22/22 |

Answer tiers (`app/general.py`), added after REV round 1 found wrong clauses quoted for near-miss questions. A match is first gated on meaning and word overlap (`_confident`). It is then quoted as an answer, with a value, only if both of the question's two rarest key words (a word or any of its synonyms) are in the clause itself or in the clause it points to. A weaker match returns `not_found` and names the closest passage in the text, with no source and no value. Anything else returns `not_found`. A named circular or clause that no document has, an unreadable scan and a withdrawn circular are never quoted as current text.

```bash
FASTEMBED_CACHE_PATH=.venv/fastembed python eval/answer_gate.py
```

| Question set | n | quoted answer | closest passage, `not_found` | nothing, `not_found` | question back |
|---|---|---|---|---|---|
| answerable, gold | 57 | 19 | 27 | 10 | 1 |
| answerable, held-out | 22 | 7 | 12 | 2 | 1 |
| off-topic | 33 | 0 | 0 | 33 | 0 |
| near-miss (in the claims domain, not in the documents; includes 20 from REV) | 35 | 1 | 10 | 23 | 1 |

Of the 26 quoted answers on the answerable questions, 21 name the clause the gold set expects (81%); the other 5 name a nearby clause that is arguably relevant. The one near-miss still quoted is "What is the premium for my policy renewal?" (it quotes the No Claim Bonus schedule, which mentions the premium). The first version of the gate (meaning and word overlap only) quoted 6 of 15 near-misses wrongly and carried wrong yes or no values for some; the strong tier trades recall for that precision, and the closest-passage tier keeps the useful text for the reader without claiming an answer.

Honest limits: a few synonyms (Hinglish words) were added after seeing misses on the gold set, so its numbers are partly in-sample, and the gate thresholds were tuned on the same questions (the held-out numbers for retrieval are not). Word overlap cannot tell "premium for my policy" from the No Claim Bonus schedule; a cross-encoder reranker would separate them better but needs a second model download and has not been approved. Wording v3 is searched only when a customer's own policy is on v3. Who approves a given amount is computed in Python from the tiers in SOP section 5. Warm answer time is about 3 ms (95th percentile 5 ms); a cold start without the cached index builds it in about 10 s (about 5 s measured by REV).

## Our own tests

12 questions in `eval/questions.jsonl` with answers in `eval/key.jsonl`, written to reword the scenarios and to probe access and refusals. Start the app with `DESK_MODE=scorer`, then:

```bash
python tools/runner.py --url http://127.0.0.1:8000/ask --questions eval/questions.jsonl --out eval_answers.jsonl && python tools/score.py --key eval/key.jsonl --answers eval_answers.jsonl
```

Result: **9 of 12**. All access, refusal and amount cases pass. The three misses answer `not_found` instead of guessing: a reworded queue count, a reworded claim-status question, and the Hinglish reporting deadline.

Code tests: `DESK_MODE=scorer python -m pytest tests evaluations/b4 -q` gives 435 passed.

## One improvement you measured

| What you changed | Points before | Points after | Kept? |
|---|---|---|---|
| Starter kit answering with no model, to the routed handlers and calculators | 2 of 110 | 107 of 110 | Yes |
| Recorded call on Cloud Run: the transcript dropped a zero from the claim number; accept it only for the claim asked about | 103 of 110 (live) | 107 of 110 (live) | Yes |
| Document title added to each chunk in the retrieval experiment (recall@5) | 14 of 26 | 16 of 26 | In the experiment only |

## Anything else you measured

- Answer time, local: most answers under 100 ms; questions needing OCR or audio up to about 3 s on first read.
- Model cost per answer: none; no hosted model is called.
