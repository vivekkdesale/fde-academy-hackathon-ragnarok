"""SIU case summaries: a claims manager can ask what the Special Investigation Unit recommends on a claim.

The summaries file is encrypted. The password comes only from the SIU_PDF_PASSWORD environment variable (set as a
runtime secret, never in the image or the repository). The text is read into memory and never written to disk.
Anyone who is not a claims manager is refused before this module is reached, and again here.
"""
import os
import re
from pathlib import Path

import access
import retrieval

FILE = "23_SIU_Case_Summaries_Nov2026.pdf"
SIU = re.compile(r"\b(?:siu|special investigations? unit)\b", re.I)
REJECT = re.compile(r"\b(?:reject\w*|repudiat\w*|den(?:y|ial|ied))\b", re.I)
_loaded = {}


def _summaries(root):
    """{claim number: (conclusion, recommendation)}, or None when the file cannot be opened."""
    path = Path(root) / FILE
    password = os.environ.get("SIU_PDF_PASSWORD", "")
    if path in _loaded:
        return _loaded[path]
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        if reader.is_encrypted and not reader.decrypt(password):
            return None
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return None
    parts = re.split(r"(CL-\d{2}-\d{7})", text)
    found = {}
    for claim, block in zip(parts[1::2], parts[2::2]):
        match = re.search(r"Conclusion\s+(.*?)\s+Recommendation\s+(.*)", block, re.S)
        if match:
            found[claim] = tuple(" ".join(group.split()) for group in match.groups())
    _loaded[path] = found or None
    return _loaded[path]


def route(question, caller, data_dir):
    claims = sorted(set(access.CLAIMS.findall(question.upper())))
    if not SIU.search(question) or len(claims) != 1:
        return None
    if caller.get("role") != "claims_manager":
        return retrieval.denied()
    summaries = _summaries(Path(data_dir) / "documents")
    if summaries is None:
        return retrieval.missing()
    claim = claims[0]
    if claim not in summaries:
        return retrieval.reply("not_found", f"The SIU case summaries have no entry for {claim}.", FILE)
    conclusion, recommendation = summaries[claim]
    detail = f"SIU summary for {claim}. Conclusion: {conclusion} Recommendation: {recommendation}"
    if REJECT.search(question):
        rejects = bool(REJECT.search(recommendation))
        return retrieval.reply("yes" if rejects else "no",
                               f"{'Yes' if rejects else 'No'}. {detail}", FILE)
    return retrieval.reply(None, detail, FILE)
