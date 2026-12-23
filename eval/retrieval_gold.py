"""Retrieval recall on eval/gold_v2.jsonl (61 questions in our own words) for the shipped search (app/search.py).
One feature off at a time: BM25 only, dense only, hybrid. Prints recall@1 and @5 per question kind, then the
raw dense similarity of off-topic questions against in-domain ones (used to set the answer gate).
Run from the repository root:  FASTEMBED_CACHE_PATH=.venv/fastembed python eval/retrieval_gold.py"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import retrieval  # noqa: E402
import search  # noqa: E402
from rank_bm25 import BM25Okapi  # noqa: E402

DATA = str(ROOT / "data")
ITEMS = [json.loads(line) for line in open(ROOT / "eval/gold_v2.jsonl", encoding="utf-8")]


def hit(c, item):
    return bool(re.search(item["file"], c["file"]) and re.search(item["loc"], c["loc"]))


def before(item):
    """The earlier tokenizer (retrieval.tokens) with flat BM25 over the same allowed clauses: no synonyms, no dense model."""
    ix = search.index(DATA, dense=False)
    pool = [c for c in ix.chunks if search.allowed(c, item["role"], None)]
    model = BM25Okapi([retrieval.tokens(c["text"]) or ["_"] for c in pool])
    scores = model.get_scores(retrieval.tokens(item["q"]))
    return [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[i])[:5]]


def main():
    rows = {"before (old tokens, flat BM25)": []}
    for it in ITEMS:
        if it["kind"] != "none":
            hits = [hit(c, it) for c in before(it)]
            rows["before (old tokens, flat BM25)"].append((it, hits[:1] == [True], any(hits)))
    for mode in ("bm25", "dense", "hybrid"):
        rows[mode] = []
        for it in ITEMS:
            if it["kind"] == "none":
                continue
            top = search.search(it["q"], DATA, role=it["role"], mode=mode, k=5)
            hits = [hit(c, it) for c in top[:5]]
            rows[mode].append((it, hits[:1] == [True], any(hits)))
    print("| Search | recall@1 | recall@5 |\n|---|---|---|")
    for mode, r in rows.items():
        print(f"| {mode if mode != 'bm25' else 'BM25 + ids + synonyms + filters'} | {sum(x[1] for x in r)}/{len(r)} | {sum(x[2] for x in r)}/{len(r)} |")
    print("\n| Question kind (hybrid) | n | recall@1 | recall@5 |\n|---|---|---|---|")
    by = defaultdict(list)
    for it, a, b in rows["hybrid"]:
        by[it["kind"]].append((a, b))
    for k, v in sorted(by.items()):
        print(f"| {k} | {len(v)} | {sum(a for a, _ in v)} | {sum(b for _, b in v)} |")
    print("\nMisses at 5 (hybrid):")
    for it, _, b in rows["hybrid"]:
        if not b:
            t = {}
            top = search.search(it["q"], DATA, role=it["role"], k=5, trace=t)
            print(f"- {it['id']} {it['q']}  -> " + "; ".join(f"{c['file'][:18]} {c['loc']}" for c in top[:3]))
    print("\nAnswer gate (app/general.py), on the same questions:")
    import general
    def accepted(q, role):
        t = {}
        search.search(q, DATA, role=role, k=5, trace=t)
        return general._confident(q, t)
    ans = [accepted(i["q"], i["role"]) for i in ITEMS if i["kind"] != "none"]
    off = [accepted(i["q"], i["role"]) for i in ITEMS if i["kind"] == "none"]
    off += [accepted(json.loads(l)["q"], "claims_executive") for l in open(ROOT / "eval/offtopic.jsonl") if json.loads(l)["kind"] == "off"]
    near = [accepted(json.loads(l)["q"], "claims_executive") for l in open(ROOT / "eval/unanswerable.jsonl")]
    print(f"answerable questions accepted {sum(ans)}/{len(ans)}; off-topic accepted {sum(off)}/{len(off)}; "
          f"near-miss (in the domain, not in the documents) accepted {sum(near)}/{len(near)}")
    print("\nDense top similarity, in-domain (min / median) vs off-topic:")
    ind, off = [], []
    for it in ITEMS:
        t = {}
        search.search(it["q"], DATA, role=it["role"], k=5, trace=t)
        (off if it["kind"] == "none" else ind).append(t["dense_top"])
    ind.sort()
    print(f"in-domain min {ind[0]}, 5th pct {ind[len(ind)//20]}, median {ind[len(ind)//2]}; off-topic {sorted(off)}")


if __name__ == "__main__":
    main()
