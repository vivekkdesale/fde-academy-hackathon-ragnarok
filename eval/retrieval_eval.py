"""Recall@1 and @5 of the deciding file and clause, for flat BM25, then two metadata changes.
Run from the repository root:  HF_HOME=.venv/hf HF_HUB_OFFLINE=1 python eval/retrieval_eval.py"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from openpyxl import load_workbook
from rank_bm25 import BM25Okapi

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import evidence
import retrieval

DOCS = ROOT / "data/documents"
# Superseded, draft, marketing, chatter and other insurers' papers are not rules (AGENTS.md rule 4).
NOT_AUTHORITY = re.compile(r"_archive|21_Other_Insurers|under_review|08_Customer_FAQ|09_Product_Brochure|"
                           r"12_Approval_Emails|13_Helpline|24_IT_Service|30_Facilities|Wording_Private_Car_v3")


def read(path):
    """(kind, text) for one file; unreadable or protected files return no text."""
    kind = {".xlsx": "spreadsheet", ".docx": "word", ".jpg": "image", ".png": "image", ".wav": "audio",
            ".pdf": "text PDF"}.get(path.suffix, "text file")
    try:
        if path.suffix == ".docx":
            return kind, retrieval.document(path)
        if path.suffix == ".xlsx":
            book = load_workbook(path, read_only=True, data_only=True)
            return kind, "\n".join(sheet.title + " " + " ".join(str(v) for v in row if v is not None)
                                   for sheet in book for row in sheet.values)
        if path.suffix == ".wav":
            return kind, evidence.audio_text(path)
        if path.suffix == ".pdf":
            try:
                layer = retrieval.document(path)
            except ValueError:
                layer = ""
            if len(layer.split()) > 120 and not re.search(r"2026.?44|Authorisation|fax|RC-2027", path.name, re.I):
                return kind, layer
            return "scan", evidence.page_text(path)
        if path.suffix in (".jpg", ".png"):
            return kind, evidence.page_text(path)
        return kind, path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return kind, ""


def chunks(path, text):
    index = retrieval.clauses(text)
    if len(index) >= 3:
        return list(index.items())
    words = text.split()
    return [(f"part {i // 150 + 1}", " ".join(words[i:i + 150])) for i in range(0, len(words), 150)]


def measure(items, corpus, keep, titled=False):
    pool = [c for c in corpus if keep(c)]
    title = (lambda c: re.sub(r"[_/.\-]+", " ", c[0]) + " ") if titled else (lambda c: "")
    model = BM25Okapi([retrieval.tokens(title(c) + c[1] + " " + c[3]) or ["_"] for c in pool])
    out = []
    for item in items:
        scores = model.get_scores(retrieval.tokens(item["q"]))
        top = [pool[i] for i in sorted(range(len(pool)), key=lambda i: -scores[i])[:5]]
        hit = [bool(re.search(item["file"], c[0]) and re.search(item["phrase"], c[3])) for c in top]
        kinds = sorted({c[2] for c in corpus if re.search(item["file"], c[0])})
        out.append((item, kinds[0] if kinds else "unread", hit[:1] == [True], any(hit)))
    return out


def main():
    items = [json.loads(line) for line in open(ROOT / "eval/retrieval_set.jsonl")]
    files = sorted(p for p in DOCS.rglob("*") if p.is_file() and not p.name.startswith("."))
    with ProcessPoolExecutor(max_workers=4) as pool:
        texts = list(pool.map(read, files))
    corpus = [(str(p.relative_to(DOCS)), label, kind, body)
              for p, (kind, text) in zip(files, texts) for label, body in chunks(p, text)]
    print(f"{len(files)} files, {len(corpus)} chunks, {sum(not t for _, t in texts)} files unread; "
          f"{len(items)} questions")
    runs = {"before (BM25 over everything)": measure(items, corpus, lambda c: True),
            "authority metadata filter": measure(items, corpus, lambda c: not NOT_AUTHORITY.search(c[0])),
            "filter + document title in each chunk": measure(items, corpus, lambda c: not NOT_AUTHORITY.search(c[0]), True)}
    print("\n| Run | recall@1 | recall@5 |\n|---|---|---|")
    for name, rows in runs.items():
        n = len(rows)
        print(f"| {name} | {sum(r[2] for r in rows)}/{n} | {sum(r[3] for r in rows)}/{n} |")
    after = runs["filter + document title in each chunk"]
    print("\n| Source kind | questions | recall@1 | recall@5 |\n|---|---|---|---|")
    for kind in sorted({r[1] for r in after}):
        rows = [r for r in after if r[1] == kind]
        print(f"| {kind} | {len(rows)} | {sum(r[2] for r in rows)} | {sum(r[3] for r in rows)} |")
    print("\nMisses at 5 (after):")
    for item, kind, _, hit5 in after:
        if not hit5:
            print(f"- {item['q']} ({kind})")


if __name__ == "__main__":
    main()
