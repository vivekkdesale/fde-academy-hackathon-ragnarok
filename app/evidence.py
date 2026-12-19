"""Local evidence extraction. Empty text means unavailable, never inferred."""
import hashlib
import io
import json
import logging
import os
import re
from pathlib import Path
import subprocess
import sys
from collections import OrderedDict
from threading import Lock

__all__ = ["page_text", "audio_text"]
_LIMIT = 32 * 1024 * 1024
_CACHE = OrderedDict()
_LOCK = Lock()
_LOG = logging.getLogger(__name__)


def page_text(path) -> str:
    """Prefer visible scan evidence over a potentially incorrect PDF layer."""
    return _extract(path, {".pdf", ".jpg", ".jpeg", ".png"})


def audio_text(path) -> str:
    """Transcribe a local WAV with an already cached English model."""
    return _extract(path, {".wav"})


def _extract(path, allowed):
    try:
        file = Path(path).resolve(strict=True)
        ext = file.suffix.lower()
        if ext not in allowed or not file.is_file() or file.stat().st_size > _LIMIT:
            return ""
        if "siu" in file.name.lower() or file.name.startswith("23_"):
            return ""
        with file.open("rb") as stream:
            data = stream.read(_LIMIT + 1)
        if not data or len(data) > _LIMIT:
            return ""
        key = (ext, hashlib.sha256(data).digest())
        # Bound native inference and parser time, including lazy model loading.
        with _LOCK:
            if key in _CACHE:
                _CACHE.move_to_end(key)
                return _CACHE[key]
            result = subprocess.run(
                [sys.executable, "-I", "-B", __file__, ext],
                input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                timeout=60 if ext == ".wav" else 30, check=True,
                env={**os.environ, "HF_HUB_OFFLINE": "1", "OMP_NUM_THREADS": "1"},
            )
            text, conflict = json.loads(result.stdout.splitlines()[-1])
            if conflict:
                _LOG.warning("PDF image and text layer differ; image takes precedence")
            if text:
                _CACHE[key] = text
                if len(_CACHE) > 64:
                    _CACHE.popitem(last=False)
            return text
    except (OSError, ValueError, TypeError, RuntimeError, IndexError, subprocess.SubprocessError):
        return ""


def _digits(text):
    # OCR often confuses zero with O in grouped amounts. Require a leading
    # digit and complete thousands group, leaving ordinary prose untouched.
    return re.sub(
        r"(?<!\d)\d[0-9oO]{0,2}(?:,[0-9oO]{2})*[,\.][0-9oO]{3}(?![0-9oO])",
        lambda m: m[0].lower().replace("o", "0"), text,
    )


def _pages(data, ext):
    from PIL import Image, ImageOps

    engine = None

    def ocr(image):
        nonlocal engine
        if image.width * image.height > 24_000_000:
            return ""
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((2400, 2400))
        try:
            import numpy as np
            from rapidocr_onnxruntime import RapidOCR

            if engine is None:
                engine = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1)
            rows, _ = engine(np.asarray(image)[:, :, ::-1].copy())
            result = "\n".join(row[1] for row in rows or ()).strip()
            if result:
                return _digits(result)
        except Exception:
            pass
        buffer = io.BytesIO()
        image.save(buffer, "PNG")
        return subprocess.run(
            ["tesseract", "stdin", "stdout", "-l", "eng"],
            input=buffer.getvalue(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            check=True, timeout=10,
        ).stdout.decode("utf-8").strip()

    if ext != ".pdf":
        with Image.open(io.BytesIO(data)) as image:
            return ocr(image), False

    from pypdf import PdfReader

    pdf = PdfReader(io.BytesIO(data))
    if pdf.is_encrypted or len(pdf.pages) > 64:
        return "", False
    output = []
    conflict = False
    for page in pdf.pages:
        images = [item.image for item in page.images if max(item.image.size) >= 300]
        try:
            layer = (page.extract_text() or "").strip()
        except Exception:
            layer = ""
        if images:
            scans = [ocr(image) for image in images]
            if not all(scans):
                return "", conflict
            visible = "\n".join(scans)
            if layer and visible.split() != layer.split():
                conflict = True
            output.append(visible)
        else:
            output.append(layer)
    return "\n\n".join(output).strip(), conflict


def _audio(data):
    import wave
    from faster_whisper import WhisperModel

    with wave.open(io.BytesIO(data)) as wav:
        if wav.getnframes() > 300 * wav.getframerate():
            return ""
    model = WhisperModel("tiny.en", local_files_only=True, device="cpu",
                         compute_type="int8", cpu_threads=2)
    segments, _ = model.transcribe(io.BytesIO(data), language="en", beam_size=3)
    return " ".join(segment.text.strip() for segment in segments).strip()


if __name__ == "__main__":
    payload = sys.stdin.buffer.read(_LIMIT + 1)
    kind = sys.argv[1]
    try:
        extracted = (_audio(payload), False) if kind == ".wav" else _pages(payload, kind)
    except Exception:
        extracted = ("", False)
    print(json.dumps(extracted))
