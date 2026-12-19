"""In-memory English dictation using only the existing local model snapshot."""
import re
from functools import lru_cache
from pathlib import Path
from threading import Lock

CACHE = (Path(__file__).resolve().parents[1] / ".venv" / "hf" / "hub"
         / "models--Systran--faster-whisper-tiny.en")
MAX_BYTES = 20 * 16000 * 2
busy = Lock()


def snapshot():
    try:
        revision = (CACHE / "refs/main").read_text().strip()
        if not re.fullmatch("[0-9a-f]{40}", revision):
            return None
        folder = CACHE / "snapshots" / revision
        # Without a tokenizer some libraries try to obtain one remotely.
        for name in ("model.bin", "tokenizer.json", "config.json", "vocabulary.txt"):
            path = folder / name
            if not path.is_file() or not path.resolve().is_relative_to(CACHE) or not path.stat().st_size:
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
