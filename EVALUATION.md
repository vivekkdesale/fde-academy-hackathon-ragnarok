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

## Our own tests

12 questions in `eval/questions.jsonl` with answers in `eval/key.jsonl`, written to reword the scenarios and to probe access and refusals. Start the app with `DESK_MODE=scorer`, then:

```bash
python tools/runner.py --url http://127.0.0.1:8000/ask --questions eval/questions.jsonl --out eval_answers.jsonl && python tools/score.py --key eval/key.jsonl --answers eval_answers.jsonl
```

Result: **9 of 12**. All access, refusal and amount cases pass. The three misses answer `not_found` instead of guessing: a reworded queue count, a reworded claim-status question, and the Hinglish reporting deadline.

Code tests: `DESK_MODE=scorer python -m pytest tests evaluations/b4 -q` gives 176 passed.

## One improvement you measured

| What you changed | Points before | Points after | Kept? |
|---|---|---|---|
| Starter kit answering with no model, to the routed handlers and calculators | 2 of 110 | 107 of 110 | Yes |
| Recorded call on Cloud Run: the transcript dropped a zero from the claim number; accept it only for the claim asked about | 103 of 110 (live) | 107 of 110 (live) | Yes |
| Document title added to each chunk in the retrieval experiment (recall@5) | 14 of 26 | 16 of 26 | In the experiment only |

## Anything else you measured

- Answer time, local: most answers under 100 ms; questions needing OCR or audio up to about 3 s on first read.
- Model cost per answer: none; no hosted model is called.
