"""Hybrid search over the claims rule documents (TASK-RET-V2).

Order of work for one question:
  1. Filter before ranking: only documents that may decide an answer, only what the caller's role may read, and one
     governing wording version when the caller names it.
  2. Rank the allowed clauses two ways: BM25 (ids such as C4A, E-07, 7.3 stay whole; a small synonym map covers
     English and Hinglish wording) and a local dense model (BGE-small through fastembed, no data leaves the server).
     Merge both rankings by reciprocal rank fusion, boost exact ids the question names, then apply a light
     document-authority multiplier (Manual 2.x: the wording beats the FAQ, the brochure and bulletins).
  3. One hop along explicit cross-references ("see section 7.3", "Annexure C", "endorsement E-07").
Read-only. Nothing here answers a scenario by name: every rule comes from the chunks, every status from metadata.
If the dense model is missing, search runs on BM25 alone and says so in the trace.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("SEARCH_CACHE", ROOT / ".cache" / "search"))
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
RRF_K = 60
W_BM25, W_DENSE = 0.5, 1.0          # tuned in eval/retrieval_gold.py (recorded in EVALUATION.md)

# Authority prior, Manual 2.x: governing wording and add-on first, then circulars, manual, SOP; summaries last.
PRIOR = {"wording": 1.0, "addon": 1.0, "circular": 0.95, "manual": 0.95, "rate": 0.95, "sop": 0.9,
         "surveyor": 0.9, "grievance": 0.9, "memo": 0.85, "bulletin": 0.7}
# Not rules: drafts, other insurers, proposals, marketing, chatter, internal IT and facilities papers.
NOT_RULES = re.compile(r"_archive|21_Other_Insurers|under_review|08_Customer_FAQ|09_Product_Brochure|12_Approval|"
                       r"13_Helpline|17_Surveyor_Field|18_Customer_Letters|19_Helpline_Rec|24_IT_Service|"
                       r"27_Fax|28_Customer_Chats|30_Facilities|23_SIU|22_Garage_Audit")
KIND = [("Policy_Wording", "wording"), ("Addon_Covers", "addon"), ("Circular_", "circular"), ("Claims_Manual", "manual"),
        ("Claims_Desk_SOP", "sop"), ("Rate_", "rate"), ("Labour_Rate", "rate"), ("Network_Garages", "rate"),
        ("Surveyor_Guidelines", "surveyor"), ("Grievance", "grievance"), ("Regional_Memos", "memo"),
        ("Weekly_Bulletins", "bulletin")]
# What a customer may read: own policy wording, add-ons, the grievance process and manual section 3 (their own claim).
CUSTOMER_KINDS = {"wording", "addon", "grievance"}

STOP = set("the a an of to in on for and or is are was were be by with as at it its this that what which how does do can "
           "could will would should my me i we our you your from under after before into if than then there their they "
           "mera mere meri mein me pe par ka ki ke ko hai hain tha agar kya kab kaise kitna kitni toh bhi aur ya se".split())
SYNONYMS = {
    "zero dep": "nil depreciation", "zd": "nil depreciation", "nil dep": "nil depreciation", "rc": "registration certificate",
    "tow": "towing", "towed": "towing", "flatbed": "towing", "hauled": "towing", "intimate": "intimation report notify",
    "intimated": "intimation", "report": "intimation notify", "reported": "intimation",
    "let you know": "intimation notify", "tell lanesure": "intimation notify", "crash": "accident loss", "accident": "loss",
    "ncb": "no claim bonus", "katega": "deduct depreciation", "kitna": "how much", "tyre": "tyres tubes",
    "tire": "tyres tubes", "battery": "batteries", "spoiler": "fibreglass", "waterlogging": "flood water ingress",
    "flood": "water ingress", "drunk": "intoxicating liquor drugs", "drink": "intoxicating liquor", "alcohol": "intoxicating liquor",
    "stolen": "theft", "stole": "theft", "totaled": "total loss", "written off": "total loss", "complain": "grievance complaint",
    "complaint": "grievance", "documents": "documents required", "papers": "documents required",
    "oil": "consumables", "coolant": "consumables", "nuts": "consumables", "deductible": "deductible excess compulsory",
    "excess": "deductible", "approve": "approval authority", "approval": "authority approves", "sign off": "approval authority approves",
    "garage": "network garage cashless", "cashless": "network garage", "update": "update customer turnaround",
    "zero depreciation": "nil depreciation", "how many times": "number of claims", "per year": "policy year",
    "sharab": "alcohol intoxicating liquor drugs", "gaadi": "car vehicle", "shikayat": "grievance complaint",
    "jawab": "resolve resolution", "kho gayi": "lost", "kho gaya": "lost", "ghante": "hours", "din": "days",
    "kharcha": "cost reimburse", "milta": "payable", "milega": "payable covered", "dena": "documents required",
    "settle": "settled", "claim karna": "claim intimate",
    "photos": "photographs", "photo": "photograph", "survey": "surveyor", "surveyor": "survey",
}
ID = re.compile(r"\b(?:LS[/-]CL[/-]\d{4}[/-]\d{1,3}|RC-\d{4}-\d{2}|E-\d{2}|G-\d{3}|(?:Schedule|Annexure|Part)\s+[A-Z]|"
                r"[A-Z]\d{1,2}[A-Z]?|\d{1,2}\.\d{1,2})\b")
TOKEN = re.compile(r"ls/cl/\d{4}/\d+|[a-z]{1,2}-\d{2,4}|\d+(?:\.\d+)+|[a-z]\d{1,2}[a-z]?\b|[a-z0-9₹%]+")
SPLIT = re.compile(r"(?m)^(?=(?:[A-Z]\d{1,2}[A-Z]?|\d{1,2}\.\d{1,2}|Schedule [A-Z]|Annexure [A-Z])[:.]?\s|\d{1,2}\. [A-Z][A-Za-z ,&/'-]{2,60}$|Part [A-Z]\. .+$)")
FOOTER = re.compile(r"(?m)^(?:LaneSure General Insurance Limited[^\n]*(?:wording|Manual|SOP|Policy|Guidelines|Circular)[^\n]*|"
                    r"Fictional document created[^\n]*|[^\n]*Page \d+ of \d+)$\n?")
REF = re.compile(r"(?:see|under|in|per|refer to)\s+(?:section\s+)?(\d{1,2}\.\d{1,2})|Annexure ([A-E])|endorsement (E-\d{2})|"
                 r"clause ([A-Z]\d{1,2}[A-Z]?)", re.I)


GENERIC = set(("claim claims policy policies lanesure cover covers covered pay paid payable pays amount much many "
               "customer insured does need must have what which when where how there same year years also very").split())
COMMON = set("please explain tell about give show want need know right able every other another before after still always "
              "never today currently there".split())


def tokens(text: str) -> list[str]:
    t = text.lower().replace("’", "'")
    extra = [v for k, v in SYNONYMS.items() if re.search(rf"\b{re.escape(k)}\b", t)]
    return [w for w in TOKEN.findall(" ".join([t] + extra)) if w not in STOP and len(w) > 1]


WITHDRAWS = re.compile(r"(?i)circular\s+LS/CL/(\d{4})/(\d{1,3})\b[^.]{0,80}?\bwithdrawn\b|withdrawal of circular\s+LS/CL/(\d{4})/(\d{1,3})")
CIRCULAR = re.compile(r"(?i)\bcircular\s+(?:no\.?\s*)?(?:LS[/-]CL[/-])?(\d{4})[/-](\d{1,3})\b|\bLS[/-]CL[/-](\d{4})[/-](\d{1,3})\b")
KEYED = re.compile(r"(?i)\b(clause|section|schedule|annexure)\s+([A-Z]\d{1,2}[A-Z]?|\d{1,2}\.\d{1,2}|[A-E])\b")
XREF = re.compile(r"\b(SOP|[Mm]anual) section (\d{1,2}(?:\.\d{1,2})?)\b")
SCHEMA = "3"


def circular_key(name: str):
    m = re.search(r"LS-CL-(\d{4})-(\d+)", name)
    return (int(m.group(1)), int(m.group(2))) if m else None


def _kind(name: str) -> str | None:
    return next((k for pat, k in KIND if pat in name), None)


def _version(name: str) -> str | None:
    m = re.search(r"Wording_Private_Car_v(\d)", name)
    return m.group(1) if m else None


def split(text: str, kind: str, label: str) -> list[tuple[str, str]]:
    """Clause or section chunks when the document has them, else overlapping 140-word windows."""
    parts = [p.strip() for p in SPLIT.split(FOOTER.sub("", text)) if p.strip()]
    out, seen = [], set()
    for p in parts:
        key = re.match(r"([A-Z]\d{1,2}[A-Z]?|\d{1,2}\.\d{1,2}|\d{1,2}(?=\. )|Schedule [A-Z]|Annexure [A-Z])", p)
        if not key or len(p.split()) < 6:
            continue
        loc = ("clause " if re.match(r"[A-Z]\d", key[1]) else "section " if re.match(r"\d", key[1]) else "") + key[1]
        if loc in seen:                         # a later table row or proposal must not replace the operative clause
            continue
        seen.add(loc)
        out.append((loc, " ".join(p.split())))
    if len(out) >= 3:
        return out
    words = text.split()
    step = 110
    return [(f"part {i // step + 1}", " ".join(words[i:i + 140])) for i in range(0, max(len(words), 1), step)
            if words[i:i + 140]]


class Index:
    def __init__(self, chunks: list[dict], vectors: np.ndarray | None):
        self.chunks, self.vectors = chunks, vectors
        self.bm25 = BM25Okapi([tokens(f"{c['title']} {c['loc']} {c['text']}") or ["_"] for c in chunks])
        self.by_loc = {(c["file"], c["loc"]): i for i, c in enumerate(chunks)}
        self.model = None
        stem = lambda w: re.sub(r"(ing|ed|es|s|ly)$", "", w) if len(w) > 4 else w
        self.stem = stem
        self.vocab = {stem(w) for c in chunks for w in re.findall(r"[a-z]+", (c["text"] + " " + c["title"]).lower())}

    def unknown(self, question: str) -> list[str]:
        """Content words of 5 or more letters that appear nowhere in the rule documents and have no synonym entry."""
        if hinglish(question):
            return []
        return [w for w in re.findall(r"[a-z]+", question.lower())
                if len(w) >= 5 and w not in STOP and w not in COMMON and self.stem(w) not in self.vocab
                and not any(re.search(rf"\b{re.escape(k)}\b", w) for k in SYNONYMS)]

    def support(self, question: str, chunk: dict) -> tuple[float, bool, bool]:
        """How well the clause itself covers the question's key words: (idf share, both of the two rarest key words present,
        the rarest present). A key word counts as present when the word or one of its synonyms is in the clause."""
        if not hasattr(self, "_df"):
            self._df = {}
            for c in self.chunks:
                for w in {w[:4] for w in tokens(c["title"] + " " + c["text"])}:
                    self._df[w] = self._df.get(w, 0) + 1
        n, df = len(self.chunks), self._df
        idf = lambda w: math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
        q = question.lower()
        skip = {w[:4] for w in STOP | GENERIC}
        groups = []
        for w in re.findall(r"[a-z0-9]+", q):
            if len(w) >= 3 and w[:4] not in skip:
                group = {w[:4]} | {x[:4] for k, v in SYNONYMS.items() if k == w for x in re.findall(r"[a-z]+", v)}
                groups.append(group)
        for k, v in SYNONYMS.items():                     # a phrase such as "let you know" or "zero dep"
            if " " in k and re.search(rf"\b{re.escape(k)}\b", q):
                groups.append({x[:4] for x in re.findall(r"[a-z]+", v)})
        groups = [g & df.keys() for g in groups]
        groups = [g - skip for g in groups if g - skip]
        if not groups:
            return 1.0, True, True
        weight = lambda g: max(idf(w) for w in g)
        have = {w[:4] for w in tokens(chunk["title"] + " " + chunk["text"] + " " + chunk["loc"])}
        present = lambda g: bool(g & have)
        order = sorted(groups, key=weight, reverse=True)
        share = sum(weight(g) for g in groups if present(g)) / sum(weight(g) for g in groups)
        return share, all(present(g) for g in order[:2]), present(order[0])

    def embed_query(self, text: str) -> np.ndarray | None:
        if self.vectors is None:
            return None
        if self.model is None:
            from fastembed import TextEmbedding
            self.model = TextEmbedding(EMBED_MODEL, cache_dir=os.environ.get("FASTEMBED_CACHE_PATH") or None)
        v = np.array(next(iter(self.model.query_embed([text]))), dtype="float32")
        return v / (np.linalg.norm(v) + 1e-9)


def _read_all(root: Path):
    """Yield (relative name, text) for every rule document. Imported late: it pulls in the OCR stack."""
    import evidence
    import retrieval
    from openpyxl import load_workbook
    for path in sorted(p for p in root.rglob("*") if p.is_file() and not p.name.startswith(".")):
        name = str(path.relative_to(root))
        if NOT_RULES.search(name) or not _kind(name):
            continue
        try:
            if path.suffix == ".docx":
                text = retrieval.document(path)
            elif path.suffix == ".xlsx":
                book = load_workbook(path, read_only=True, data_only=True)
                text = "\n".join(s.title + " " + " ".join(str(v) for v in row if v is not None)
                                 for s in book for row in s.values)
            elif path.suffix == ".pdf":
                try:
                    text = retrieval.document(path)
                except ValueError:
                    text = ""
                if len(text.split()) <= 120 or re.search(r"scanned|RC-2027", path.name, re.I):
                    text = evidence.page_text(path)
            else:
                text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        if text.strip():
            yield name, text


def build(data_dir: str) -> list[dict]:
    root = Path(data_dir) / "documents"
    chunks = []
    for name, text in _read_all(root):
        kind = _kind(name)
        title = re.sub(r"[_./-]+", " ", Path(name).stem)
        for loc, body in split(text, kind, name):
            chunks.append({"file": Path(name).name, "loc": loc, "kind": kind, "version": _version(name),
                           "title": title, "text": body})
    clean = set()                      # words of the documents with a real text layer; a scan is judged against them
    for c in chunks:
        if not re.search(r"scanned|RC-2027", c["file"]):
            clean |= set(re.findall(r"[a-z]{3,}", c["text"].lower()))
    for c in chunks:
        words = re.findall(r"[a-z]{3,}", c["text"].lower())
        c["quality"] = round(sum(w in clean for w in words) / max(len(words), 1), 2)
    for c in chunks:                   # "Circular X is withdrawn" marks X, so it is never quoted as current
        for m in WITHDRAWS.finditer(c["text"]):
            year, num = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            for d in chunks:
                if circular_key(d["file"]) == (int(year), int(num)):
                    d["withdrawn_by"] = c["file"]
    return chunks


_INDEX: dict[str, Index] = {}


def index(data_dir: str, dense: bool = True) -> Index:
    key = f"{data_dir}|{dense}"
    if key not in _INDEX:
        files = sorted(p for p in (Path(data_dir) / "documents").rglob("*") if p.is_file())
        digest = hashlib.sha256(SCHEMA.encode())
        for p in files:                                   # the content, so a same-size edit never serves stale chunks
            digest.update(p.name.encode())
            digest.update(p.read_bytes())
        stamp = digest.hexdigest()[:16]
        CACHE.mkdir(parents=True, exist_ok=True)
        meta, vec = CACHE / f"{stamp}.json", CACHE / f"{stamp}.npy"
        chunks = json.loads(meta.read_text()) if meta.exists() else None
        if chunks is None:
            chunks = build(data_dir)
            meta.write_text(json.dumps(chunks))
        vectors = None
        if dense:
            if vec.exists():
                vectors = np.load(vec)
            else:
                try:
                    from fastembed import TextEmbedding
                    model = TextEmbedding(EMBED_MODEL, cache_dir=os.environ.get("FASTEMBED_CACHE_PATH") or None)
                    vectors = np.array(list(model.embed([f"{c['title']} {c['loc']}. {c['text']}"[:1800] for c in chunks])),
                                       dtype="float32")
                    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-9
                    np.save(vec, vectors)
                except Exception as error:      # no model: BM25 still answers
                    print(f"search: dense off ({type(error).__name__})")
        _INDEX[key] = Index(chunks, vectors)
    return _INDEX[key]


def allowed(c: dict, role: str, version: str | None) -> bool:
    if role == "customer" and not (c["kind"] in CUSTOMER_KINDS or (c["kind"] == "manual" and re.match(r"section 3\.", c["loc"]))):
        return False
    if c["kind"] == "wording":
        if version:
            return c["version"] == str(version)
        return c["version"] in ("4", "5")        # v3 only when the policy's own version is named
    return True


def search(question: str, data_dir: str, role: str = "claims_executive", version: str | None = None,
           k: int = 5, mode: str = "hybrid", trace: dict | None = None) -> list[dict]:
    ix = index(data_dir, dense=mode in ("hybrid", "dense"))
    dense_top = bm25_top = 0.0
    named = {(int(a or c), int(b or d)) for a, b, c, d in CIRCULAR.findall(question)}
    ok = [i for i, c in enumerate(ix.chunks) if allowed(c, role, version)
          and (not c.get("withdrawn_by") or circular_key(c["file"]) in named)]
    lists = {}
    if mode in ("hybrid", "bm25"):
        s = ix.bm25.get_scores(tokens(question))
        lists["bm25"] = ([i for i in sorted(ok, key=lambda i: -s[i]) if s[i] > 0][:50], W_BM25)
        bm25_top = float(max((s[i] for i in ok), default=0.0))
    if mode in ("hybrid", "dense"):
        q = ix.embed_query(question)
        if q is not None:
            sims = ix.vectors @ q
            lists["dense"] = (sorted(ok, key=lambda i: -sims[i])[:50], W_DENSE)
            dense_top = float(max(sims[i] for i in ok)) if ok else 0.0
    ids = [m.upper().replace("-", "/") if m.upper().startswith("LS") else m for m in ID.findall(question)]
    if ids:
        norm = lambda s: re.sub(r"[\s/_-]+", "", s.lower())
        hit = [i for i in ok if any(norm(x) in (norm(ix.chunks[i]["loc"].split()[-1]), norm(ix.chunks[i]["loc"])) or norm(x) in norm(ix.chunks[i]["file"])
                                    for x in ids)]
        hit += [i for i in ok if circular_key(ix.chunks[i]["file"]) in named and i not in hit]
        if hit and len(hit) < 30:
            lists["id"] = (hit, 1.0)
    elif named:
        hit = [i for i in ok if circular_key(ix.chunks[i]["file"]) in named]
        if hit:
            lists["id"] = (hit, 1.0)
    missing = [f"circular {y}/{n}" for y, n in named if not any(circular_key(c["file"]) == (y, n) for c in ix.chunks)]
    for kind_word, ident in KEYED.findall(question):      # a clause or section the question names, but no document has
        loc = f"{kind_word.lower()} {ident}".lower().replace("clause ", "clause ").strip()
        if not any(c["loc"].lower() == loc for c in ix.chunks):
            missing.append(loc)
    fused: dict[int, float] = {}
    for rows, weight in lists.values():
        for r, i in enumerate(rows):
            fused[i] = fused.get(i, 0.0) + weight / (RRF_K + r + 1)
    for i in fused:
        fused[i] *= PRIOR.get(ix.chunks[i]["kind"], 0.8)
    rank = {m: {i: r for r, i in enumerate(rows[:10])} for m, (rows, _) in lists.items() if m in ("bm25", "dense")}
    both = [rank["bm25"][i] + rank["dense"][i] for i in rank.get("bm25", {}) if i in rank.get("dense", {})]
    agree = min(both, default=99)
    ranked = sorted(fused, key=lambda i: -fused[i])
    top, seen = [], {}
    for i in ranked:               # wording v4 and v5 repeat most clauses: keep the best copy, note the other versions
        c = ix.chunks[i]
        key = (c["kind"], c["loc"]) if c["kind"] == "wording" else (c["file"], c["loc"])
        if key in seen:
            seen[key].setdefault("versions", []).append(c["version"])
            continue
        top.append(i)
        seen[key] = {}
        if len(top) >= max(k, 8):
            break
    out = [{**ix.chunks[i], "score": round(fused[i], 5), "via": "search"} for i in top[:k]]
    have = {(c["file"], c["loc"]) for c in out}
    for c in list(out[:3]):                      # one hop along explicit references, same file
        for m in REF.finditer(c["text"]):
            sec, ann, end, cl = m.groups()
            loc = f"section {sec}" if sec else f"clause {cl.upper()}" if cl else f"Annexure {ann}" if ann else None
            j = ix.by_loc.get((c["file"], loc)) if loc else None
            if j is not None and (c["file"], loc) not in have and allowed(ix.chunks[j], role, version):
                out.append({**ix.chunks[j], "score": 0.0, "via": f"reference from {c['loc']}"})
                have.add((c["file"], loc))
    for c in list(out[:3]):                      # a clause that only points at "SOP section 7" or "manual section 4.9"
        for m in XREF.finditer(c["text"]):
            doc, sec = m.groups()
            prefix = "04_Claims_Desk_SOP" if doc.lower() == "sop" else "16_Motor_Claims_Manual"
            j = next((i for i, d in enumerate(ix.chunks) if d["file"].startswith(prefix) and d["loc"] == f"section {sec}"), None)
            if j is not None and (ix.chunks[j]["file"], ix.chunks[j]["loc"]) not in have and allowed(ix.chunks[j], role, version):
                out.append({**ix.chunks[j], "score": 0.0, "via": f"reference from {c['loc']}"})
                have.add((ix.chunks[j]["file"], ix.chunks[j]["loc"]))
    if trace is not None:
        trace.update(question=question, role=role, version=version, allowed=len(ok), lists={m: len(r) for m, (r, _) in lists.items()},
                     ids=ids, named_missing=missing, agree=agree, unknown=ix.unknown(question), id_hit=bool(lists.get("id")), dense_top=round(dense_top, 3), bm25_top=round(bm25_top, 2), top=[(c["file"], c["loc"], c["score"], c["via"]) for c in out])
    return out


HINGLISH = set("mera mere meri mein pe par ka ki ke ko hai hain tha agar kya kab kaise kitna kitni kitne toh bhi aur ya se "
               "karna hota hoga milta milega kharcha kho gayi gaya chalayi gaadi sharab shikayat jawab ghante din".split())


def hinglish(question: str) -> bool:
    return len(HINGLISH & set(re.findall(r"[a-z]+", question.lower()))) >= 2
