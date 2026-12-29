"""In-memory English dictation using only the existing local model snapshot."""
import re
import os
from functools import lru_cache
from pathlib import Path
from threading import Lock

CACHE = (Path(os.environ.get("HF_HOME") or Path(__file__).resolve().parents[1] / ".venv" / "hf") / "hub"
         / "models--Systran--faster-whisper-tiny.en").resolve()
MAX_BYTES = 20 * 16000 * 2
busy = Lock()


SPOKEN = "zero one two three four five six seven eight nine".split()
WORD = r"(?:oh|" + "|".join(SPOKEN) + r")\b"
PREFIX = r"\bC[ .-]*L(?![a-z])[ .,-]*"


def tidy(text):
    """Writes a spoken claim number the way the database holds it, only when it is unambiguous. A number is never
    completed from a later word: in any doubt the text stays as heard, for the user to correct."""
    def words(match):
        heard = re.findall(WORD, match[1], flags=re.I)
        digits = "".join("0" if w.lower() == "oh" else str(SPOKEN.index(w.lower())) for w in heard)
        return f"CL-{digits[:2]}-{digits[2:]}"

    # numerals: a two-digit year and then all seven digits
    text = re.sub(PREFIX + r"(\d{2})[ ,-]{0,2}(\d{3})[ -]?(\d{4})(?!\d)", r"CL-\1-\2\3", text, flags=re.I)
    # words: exactly nine digit words, followed by the end of the phrase
    end = r"(?=\s*(?:[?.!,;]|$|please\b))(?![ .,;?!-]*(?:\d|" + WORD + r"))"
    return re.sub(PREFIX + r"((?:" + WORD + r"[ .,-]+){8}" + WORD + r")" + end, words, text, flags=re.I).strip()


def snapshot():
    try:
        revision = (CACHE / "refs/main").read_text().strip()
        if not re.fullmatch("[0-9a-f]{40}", revision):
            return None
        folder = CACHE / "snapshots" / revision
        # Without a tokenizer some libraries try to obtain one remotely.
        for name in ("model.bin", "tokenizer.json", "config.json", "vocabulary.txt"):
            path = folder / name
            # Snapshot files are links into the hub's shared blobs folder, so they may resolve anywhere inside the
            # hub folder (CACHE.parent), but never outside it.
            if not path.is_file() or not path.resolve().is_relative_to(CACHE.parent) or not path.stat().st_size:
                return None
        return folder
    except (OSError, ValueError):
        return None


@lru_cache(maxsize=1)
def _load(folder):
    from faster_whisper import WhisperModel
    return WhisperModel(str(folder), local_files_only=True, device="cpu", compute_type="int8", cpu_threads=2)


def transcribe(pcm):
    import numpy as np

    folder = snapshot()
    if not folder:
        raise ValueError("Offline model unavailable")
    samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768
    if np.max(np.abs(samples)) < 0.001:
        return ""
    segments, _ = _load(folder).transcribe(samples, language="en", beam_size=2,
                                            condition_on_previous_text=False, vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments).strip()[:4096]
