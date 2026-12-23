"""Answer-level outcome of app/general.py on the question sets: a strong answer (quoted, with a source), a not_found that
names the closest passage, a question back, or nothing. A strong answer to an off-topic or near-miss question is wrong.
Run from the repository root:  FASTEMBED_CACHE_PATH=.venv/fastembed python eval/answer_gate.py"""
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
import general  # noqa: E402

DATA = str(ROOT / "data")
con = sqlite3.connect(f"file:{DATA}/database/lanesure_claims.db?mode=ro", uri=True)
CUSTOMER = con.execute("SELECT customer_id FROM policies WHERE wording_version IN ('v4','4') LIMIT 1").fetchone()[0]


def load(name):
    return [json.loads(line) for line in open(ROOT / "eval" / name, encoding="utf-8")]


def outcome(q, role):
    caller = {"role": role, "id": CUSTOMER if role == "customer" else "ST-003"}
    r = general.answer(q, caller, DATA)
    if r is None:
        return "nothing"
    if r["value"] == "not_found":
        return "closest" if "closest passage" in r["answer"] else "not_found"
    return "question" if r["value"] is None and not r["sources"] else "strong"


def rows(items):
    out = {}
    for it in items:
        o = outcome(it["q"], it.get("role", "claims_executive"))
        out[o] = out.get(o, 0) + 1
    return out


if __name__ == "__main__":
    gold = [i for i in load("gold_v2.jsonl") if i["kind"] != "none"]
    off = [i for i in load("gold_v2.jsonl") if i["kind"] == "none"] + [i for i in load("offtopic.jsonl") if i["kind"] == "off"]
    for name, items in (("answerable (gold, 57)", gold), ("answerable (held-out)", load("heldout_v2.jsonl")),
                        ("off-topic", off), ("near-miss (in the domain, not in the documents)", load("unanswerable.jsonl"))):
        print(f"{name}: {len(items)} -> {rows(items)}")
