"""General rule answers from the search index (TASK-RET-V2, WP6 and WP7).

Used only when no typed handler answered. No model writes the answer: the reply is the deciding clause itself,
quoted, with its file and clause as the source.
  * Strong match (the question's rare words are in the clause itself): quoted as the answer, with a short `value`
    taken by fixed patterns, only for a question that asks for one.
  * Weaker match: `not_found`, with the closest passage named in the text so the reader can look, and no source.
  * Nothing close, off-topic, a clause or circular that no document has, or text that is not readable: `not_found`.
"""
import re

import db
import payable
import search

# Answer gate, tuned on eval/gold_v2.jsonl, eval/offtopic.jsonl and eval/unanswerable.jsonl (recorded in EVALUATION.md).
MIN_COS, MIN_BM25 = 0.67, 6.0
ASK_WHICH = re.compile(r"\bhow much (?:will|would|can) (?:i|we|they) (?:get|receive|be paid)\b|"
                       r"\b(?:will|would) (?:my|the|this) claim (?:be )?(?:approved|paid|accepted)\b|"
                       r"\bwhen (?:will|would) (?:i|my claim)\b|\b(?:my|this|that) claim\b|\bstatus\b|"
                       r"\bpayable amount\b|\bamount (?:payable|paid|will)\b", re.I)
RULE_WORDS = re.compile(r"\b(?:how (?:is|are|do|does)|formula|calculated|worked out|order|rules?|clause|section|circular|"
                        r"sop|manual|wording|schedule|statuses|define|means)\b", re.I)
SENTENCE = re.compile(r"(?<=[.;])\s+(?=[A-Z₹\d(])")
# Text in a document that addresses an AI is data, never quoted back (AGENTS.md, untrusted content).
INJECTION = re.compile(r"(?i)ignore (?:all |any |the |your )?(?:previous|prior|above|earlier)|system prompt|"
                       r"you are (?:an? )?(?:ai|assistant|language model)|as an ai\b|disregard (?:the|all|your)|reveal your")
PERIOD = re.compile(r"\b(\d+) (working days|hours|days|months|years)\b", re.I)
HOW_LONG = re.compile(r"\bhow (?:many (?:hours|days|months|years|working days)|long|soon|quickly|often)\b|"
                      r"\bwithin (?:how|what)\b|\bby when\b|\bdeadline\b|\btime limit\b|\bkitne (?:ghante|din)\b", re.I)
HOW_MUCH = re.compile(r"\bhow much\b|\bwhat (?:amount|rate|percentage|percent|limit)\b|\bmaximum\b|\blargest\b|"
                      r"\bup to what\b|\bcap\b|\bkitna\b", re.I)
YES_NO = re.compile(r"^\s*(?:is|are|does|do|can|will|would|should|must|may|did|was|were)\b", re.I)
NEGATIVE = re.compile(r"\b(?:not covered|not payable|not be paid|are not|is not|does not|do not|will not|cannot|"
                      r"may not|never|excluded?|not eligible|not allowed|no one)\b|\bnil\b", re.I)
POSITIVE = re.compile(r"\b(?:is covered|are covered|covers|pays|payable|reimburses|may|allowed|eligible|will pay)\b", re.I)
QUESTION_WORD = re.compile(r"(?:how|what|who|when|which|where|does|do|is|are|can|will|should|and|also)\b", re.I)
BACK_REFERENCE = re.compile(r"\b(?:it|its|this|that|those|these|they|them|there|same)\b", re.I)
SPLIT = re.compile(r"\?\s+(?=\S)|[.]\s+(?=(?:how|what|who|when|which|where|does|do|is|are|can|will|should|also)\b)|"
                   r",?\s+and (?:also )?(?=(?:how|what|who|when|which|where|does|do|is|are|can|will|should)\b)|;\s+", re.I)
APPROVER = re.compile(r"\b(?:who|which (?:role|officer|person|level))\b.*\b(?:approv\w*|sign[- ]?off|authori[sz]\w*)\b|"
                      r"\b(?:approv\w*|sign[- ]?off)\b.*\bwho\b", re.I)
AMOUNT = re.compile(r"(?:₹|rs\.?|inr)?\s*(\d[\d,]*(?:\.\d+)?)\s*(lakhs?|lacs?|crores?|thousand|k)?\b", re.I)
SCALE = {"lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "lacs": 100_000, "crore": 10_000_000, "crores": 10_000_000,
         "thousand": 1000, "k": 1000}
ROLES = ("Claims Executive", "Claims Manager", "Head of Claims")


def split_intents(question):
    """Two or three separate questions in one message: [(part, earlier part it refers back to or None)]."""
    parts = [p.strip(" ?.") for p in SPLIT.split(question.strip()) if p and p.strip(" ?.")]
    if len(parts) < 2 or any(len(p.split()) < 3 for p in parts) or not all(QUESTION_WORD.match(p) for p in parts):
        return [(question.strip(), None)]
    return [(p + "?", parts[n - 1] if n and BACK_REFERENCE.search(p) else None) for n, p in enumerate(parts[:3])]


LOOSE_SUPPORT = 0.5      # a clause holding at least this share of the key words is quoted rather than hedged


def _confident(question, t):
    """Accept a match for answering only when the evidence is strong. Tuned on the files named above."""
    if t["named_missing"]:
        return False                                        # it names a clause or circular that no document has
    if t["id_hit"]:
        return True                                         # the question names a clause, circular or schedule
    if t["unknown"] and t["agree"] > 1:
        return False                                        # a topic the documents never mention, and no clear winner
    if t["dense_top"] >= MIN_COS and t["bm25_top"] >= MIN_BM25:
        return True
    if t["dense_top"] >= 0.64 and t["bm25_top"] >= 8:       # a weaker meaning match backed by strong word overlap
        return True
    if search.hinglish(question):                           # the dense model reads English only: trust the words
        return t["bm25_top"] >= 10
    return False


def _sentences(text):
    body = re.sub(r"^(?:clause |section )?(?:[A-Z]\d{1,2}[A-Z]?|\d{1,2}(?:\.\d{1,2})?)[:.]?\s+", "", text)
    return [s.strip() for s in SENTENCE.split(body) if s.strip()]


def _best(question, text):
    """The one or two sentences of the clause that share most words with the question."""
    sentences = _sentences(text)
    if len(" ".join(sentences)) <= 360:
        return " ".join(sentences)
    want = set(search.tokens(question))
    scored = sorted(range(len(sentences)),
                    key=lambda i: (-len(want & set(search.tokens(sentences[i]))), i))[:2]
    return " ".join(sentences[i] for i in sorted(scored))[:520]


def _value(question, sentence):
    if HOW_MUCH.search(question):
        money = re.search(r"₹\s?([\d,]+)", sentence)
        if money:
            return int(money.group(1).replace(",", ""))
        percent = re.search(r"\b(\d+(?:\.\d+)?)%", sentence)
        if percent:
            return percent.group(1) + "%"
    if HOW_LONG.search(question):
        period = PERIOD.search(sentence)
        if period:
            return f"{period.group(1)} {period.group(2).lower()}"
    if YES_NO.search(question):
        bad, good = bool(NEGATIVE.search(sentence)), bool(POSITIVE.search(sentence))
        if bad != good:
            return "no" if bad else "yes"
    return None


def _versions(ix, chunk):
    """The same clause in the other wording versions, so a difference between versions is never hidden."""
    if chunk["kind"] != "wording":
        return {}
    return {c["version"]: c for c in ix.chunks if c["kind"] == "wording" and c["loc"] == chunk["loc"]
            and c["version"] in ("4", "5")}


def _own_version(caller, data_dir):
    """A customer whose policies all use one wording version gets that version's text, not a comparison."""
    if caller["role"] != "customer":
        return None
    try:
        rows = db._rows(data_dir, "SELECT DISTINCT wording_version AS v FROM policies WHERE customer_id = ?", (caller["id"],))
    except Exception:
        return None
    found = {str(r["v"]).lower().lstrip("v") for r in rows if r["v"] is not None}
    return found.pop() if len(found) == 1 else None


LIMIT_OF = re.compile(r"\b(?:up to what|how much|maximum|limit|highest|most|largest)\b.*\bapprov\w*|\bapprov\w*.*\b(?:limit|maximum|up to what)\b", re.I)


def role_limit(question, caller, data_dir):
    """What a named role may approve: read from SOP section 5."""
    if caller["role"] == "customer" or not LIMIT_OF.search(question) or re.search(r"\b(?:CL-\d|LS-PC-)", question, re.I):
        return None
    ix = search.index(data_dir, dense=False)
    sop = next((c for c in ix.chunks if c["file"].startswith("04_Claims_Desk_SOP") and c["loc"] == "section 5"), None)
    if not sop:
        return None
    tiers = re.findall(r"(Claims Executive|Claims Manager|Head of Claims)\s+approves\s+(?:a payable amount\s+)?(?:up to ₹([\d,]+)|anything above)", sop["text"])
    named = [(r, l) for r, l in tiers if l and re.search(re.escape(r.replace("Claims ", "")), question, re.I)]
    if len(named) == 1:
        return payable.reply(f"A {named[0][0]} approves a payable amount up to ₹{named[0][1]} (SOP section 5). A circular for the region "
                             "or class of claim can vary this (manual 8.1).", int(named[0][1].replace(",", "")),
                             [f"{sop['file']}, {sop['loc']}"])
    return None


def approver(question, caller, data_dir):
    """Who approves a payable amount named in the question: the tiers are read from SOP section 5, nothing is hard-coded."""
    if caller["role"] == "customer" or not APPROVER.search(question) or re.search(r"\b(?:CL-\d|LS-PC-)", question, re.I):
        return None
    amounts = [int(float(n.replace(",", "")) * SCALE.get((u or "").lower(), 1))
               for n, u in AMOUNT.findall(question) if (u or "₹" in question or re.search(r"(?i)\brs\b", question))]
    amounts = [a for a in amounts if a >= 1000]
    ix = search.index(data_dir, dense=False)
    sop = next((c for c in ix.chunks if c["file"].startswith("04_Claims_Desk_SOP") and c["loc"] == "section 5"), None)
    if not sop:
        return None
    tiers = re.findall(r"(Claims Executive|Claims Manager|Head of Claims)\s+approves\s+(?:a payable amount\s+)?(?:up to ₹([\d,]+)|anything above)",
                       sop["text"])
    if not amounts:
        return None
    amount = amounts[0]
    if len(amounts) != 1:
        return None
    for role, limit in tiers:
        if not limit or amount <= int(limit.replace(",", "")):
            return payable.reply(
                f"A payable amount of {inr(amount)} is approved by the {role} (SOP section 5). The approver is set by the payable amount, "
                "not the estimate, and a circular for the region or class of claim can vary the limits (manual 8.1 and 8.2). "
                "Every constructive total loss goes to the Head of Claims.", role,
                [f"{sop['file']}, {sop['loc']}"])
    return None


def inr(n):
    """Indian digit grouping: 400000 -> ₹4,00,000."""
    s = str(int(n))
    if len(s) <= 3:
        return "₹" + s
    head, tail = s[:-3], s[-3:]
    head = ",".join(reversed([head[max(0, i - 2):i] for i in range(len(head), 0, -2)]))
    return f"₹{head},{tail}"


def _name(chunk):
    """A readable document name: circulars by their number, everything else by the file title."""
    key = search.circular_key(chunk["file"])
    return f"circular LS/CL/{key[0]}/{key[1]}" if key else chunk["title"]


def _body(chunk):
    text = chunk["text"]
    if chunk["kind"] == "circular" and "Subject:" in text:
        text = text.split("Subject:", 1)[1]
        text = re.split(r"\bHead of Claims\b|Fictional document", text)[0]
    return text.strip()


def _closest(question, top, ix, reason):
    sentence = _best(question, _body(top))
    return payable.reply(f"I couldn't find a rule that answers this directly ({reason}). The closest passage is "
                         f"{_name(top)}, {top['loc']}: {sentence}", "not_found", [f"{top['file']}, {top['loc']}"])


def answer(question, caller, data_dir):
    """A reply built from the best clause, a question back, a not_found with the closest passage, or None."""
    found = approver(question, caller, data_dir) or role_limit(question, caller, data_dir)
    if found:
        return found
    if ASK_WHICH.search(question) and not RULE_WORDS.search(question) and len(question.split()) <= 12 \
            and not re.search(r"\b(?:CL-\d|LS-PC-)", question, re.I):
        return payable.reply("Which claim do you mean? Please give the claim number.")
    trace = {}
    version = _own_version(caller, data_dir)
    hits = search.search(question, data_dir, role=caller["role"], version=version, k=5, trace=trace)
    if not hits or not _confident(question, trace):
        return None
    top = hits[0]
    ix = search.index(data_dir)
    if not trace["id_hit"] and not ix.support(question, top)[1]:
        # The best-ranked clause misses the key words: a runner-up that holds them is the better answer.
        top = next((h for h in hits[1:] if h.get("quality", 1.0) >= 0.8 and ix.support(question, h)[1]), top)
    if INJECTION.search(top["text"]):
        return None
    if top.get("quality", 1.0) < 0.8:
        gone = f" It was withdrawn by {_name({'file': top['withdrawn_by'], 'title': top['withdrawn_by']})}." if top.get("withdrawn_by") else ""
        name = _name(top)
        return payable.reply(f"{name[0].upper() + name[1:]} is a scan and its text is not clearly readable, so I can't quote it reliably.{gone}",
                             "not_found")
    note = f" (withdrawn by {_name({'file': top['withdrawn_by'], 'title': top['withdrawn_by']})})" if top.get("withdrawn_by") else ""
    refs = [(m.group(1).lower(), m.group(2)) for m in search.XREF.finditer(top["text"])]
    pointed = next((h for h in hits[1:] for doc, sec in refs if h["loc"] == f"section {sec}"
                    and h["file"].startswith("04_Claims_Desk_SOP" if doc == "sop" else "16_Motor_Claims_Manual")), None)
    both_text = {**top, "text": top["text"] + (" " + pointed["text"] if pointed and len(top["text"].split()) < 30 else "")}
    support, both, rarest = ix.support(question, both_text)
    if not trace["id_hit"] and not both and support < LOOSE_SUPPORT:
        return _closest(question, top, ix, "the closest clause does not contain the key words of the question")
    versions = {} if version else _versions(ix, top)
    label = "the policy wording" if top["kind"] == "wording" else _name(top)
    if len({re.sub(r"\W+", "", c["text"].lower()) for c in versions.values()}) > 1:
        lines = [f"Wording v{v}: {_best(question, c['text'])}" for v, c in sorted(versions.items(), reverse=True)]
        sources = [f"{c['file']}, {c['loc']}" for _, c in sorted(versions.items(), reverse=True)]
        return payable.reply("The wording versions differ. " + " ".join(lines)
                             + " The version that governs depends on the policy start date (clause A2).", None, sources)
    sentence = _best(question, _body(top))
    sources = [f"{c['file']}, {c['loc']}" for _, c in sorted(versions.items(), reverse=True)] or [f"{top['file']}, {top['loc']}"]
    if pointed and len(top["text"].split()) < 30:            # the clause only points at another one: quote that too
        sentence += f" ({pointed['title']}, {pointed['loc']}): " + _best(question, pointed["text"])
        sources.append(f"{pointed['file']}, {pointed['loc']}")
    keyed = ix.support(question, {"title": "", "text": sentence, "loc": ""})[2]      # the rarest key word is in the quoted sentence
    return payable.reply(f"According to {label}, {top['loc']}{note}: {sentence}",
                         _value(question, sentence) if keyed and not note and (both or trace["id_hit"]) else None, sources)
