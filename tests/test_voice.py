"""Voice stays on our own server: claim numbers are tidied, only signed-in users can dictate."""
import base64
import json
import sqlite3
import wave
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import demo_ui
import dictation

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.mark.parametrize("heard,written", [
    ("What is the status of C L 26 0001534?", "What is the status of CL-26-0001534?"),
    ("CL two six zero zero zero one five three four please", "CL-26-0001534 please"),
    ("status of C.L. 26-000-1534", "status of CL-26-0001534"),
    ("claim CL260001534?", "claim CL-26-0001534?"),
    ("my class 260001534", "my class 260001534"),
    ("CL 26 001534", "CL 26 001534"),  # a digit short: left as heard, not guessed
    ("CL 26 00015345", "CL 26 00015345"),
    ("one claim in two days", "one claim in two days"),
    ("CL 26 001534 one more thing", "CL 26 001534 one more thing"),
    ("CL 26 001534 oh and what is payable", "CL 26 001534 oh and what is payable"),
    ("CL 26 001534, 2 days late", "CL 26 001534, 2 days late"),
    ("CL two six zero zero zero one five three four five", "CL two six zero zero zero one five three four five"),
    ("CL two six zero zero zero one five three one more thing", "CL two six zero zero zero one five three one more thing"),
    ("CL 26 0001534 2 days late", "CL-26-0001534 2 days late"),
    ("claim CL26,0001534?", "claim CL-26-0001534?"),
    ("claim C L two six, zero zero zero, one five three four?", "claim CL-26-0001534?"),
])
def test_claim_numbers_are_tidied_and_nothing_else(heard, written):
    assert dictation.tidy(heard) == written


def client(monkeypatch):
    monkeypatch.setenv("DEMO_SESSION_SECRET", "test-only-secret-0123456789abcdefghij")
    monkeypatch.setenv("DEMO_ACCOUNTS", json.dumps({}))
    monkeypatch.delenv("DEMO_COOKIE_SECURE", raising=False)
    app = FastAPI()
    demo_ui.install(app, lambda req: {}, dict, str(DATA))
    return TestClient(app)


def verify(c):
    con = sqlite3.connect(f"file:{DATA / 'database' / 'lanesure_claims.db'}?mode=ro", uri=True)
    phone = con.execute("SELECT phone FROM customers WHERE customer_id = 'CU-10046'").fetchone()[0]
    con.close()
    body = {"registration_no": "TS09HY6441", "phone": phone}
    assert c.post("/demo/customer/verify", json=body).status_code == 200


def audio(data):
    return {"audio": base64.b64encode(data).decode()}


def test_dictation_needs_a_session(monkeypatch):
    monkeypatch.setattr(dictation, "transcribe", lambda pcm: pytest.fail("transcribed without a session"))
    assert client(monkeypatch).post("/demo/dictate", json=audio(b"\0" * 6400)).status_code == 401


@pytest.mark.parametrize("data", [b"\0" * 100, b"\0" * 6401, b"\0" * (dictation.MAX_BYTES + 2)])
def test_bad_lengths_are_rejected(monkeypatch, data):
    monkeypatch.setattr(dictation, "transcribe", lambda pcm: pytest.fail("transcribed a bad recording"))
    c = client(monkeypatch)
    verify(c)
    assert c.post("/demo/dictate", json=audio(data)).status_code in (400, 413)


def test_a_verified_customer_gets_tidied_text(monkeypatch):
    monkeypatch.setattr(dictation, "transcribe", lambda pcm: "status of C L 26 0001534")
    c = client(monkeypatch)
    verify(c)
    assert c.post("/demo/dictate", json=audio(b"\0" * 6400)).json() == {"text": "status of CL-26-0001534"}


def test_an_oversized_or_broken_body_is_refused(monkeypatch):
    monkeypatch.setattr(dictation, "transcribe", lambda pcm: pytest.fail("transcribed a bad recording"))
    c = client(monkeypatch)
    assert c.post("/demo/dictate", content=b"x" * 2_000_000).status_code == 401  # session first
    verify(c)
    assert c.post("/demo/dictate", content=b"x" * 2_000_000).status_code == 413
    assert c.post("/demo/dictate", content=b"not json").status_code == 400


@pytest.mark.skipif(dictation.snapshot() is None, reason="speech model not downloaded")
def test_the_local_model_hears_the_sample_call():
    np = pytest.importorskip("numpy")
    with wave.open(str(next(DATA.rglob("*.wav")))) as w:
        rate, channels, frames = w.getframerate(), w.getnchannels(), w.readframes(w.getframerate() * 12)
    samples = np.frombuffer(frames, dtype="<i2")[::channels].astype(np.float32)
    at = np.linspace(0, len(samples) - 1, int(len(samples) * 16000 / rate))
    pcm = np.interp(at, np.arange(len(samples)), samples).astype("<i2").tobytes()
    assert "claim" in dictation.transcribe(pcm).lower() or "call" in dictation.transcribe(pcm).lower()


def _model(hub, blobs):
    """A model folder laid out as the hub library does: snapshot files are links into a blobs folder."""
    repo = hub / "models--Systran--faster-whisper-tiny.en"
    revision = "a" * 40
    snap = repo / "snapshots" / revision
    snap.mkdir(parents=True)
    (repo / "refs").mkdir()
    (repo / "refs" / "main").write_text(revision)
    blobs.mkdir(parents=True, exist_ok=True)
    for name in ("model.bin", "tokenizer.json", "config.json", "vocabulary.txt"):
        (blobs / name).write_bytes(b"x")
        (snap / name).symlink_to(blobs / name)
    return repo.resolve(), snap


def test_a_model_whose_files_sit_in_the_shared_blobs_folder_is_found(tmp_path, monkeypatch):
    repo, snap = _model(tmp_path / "hub", tmp_path / "hub" / "blobs")  # blobs beside the model folder, in the hub
    monkeypatch.setattr(dictation, "CACHE", repo)
    assert dictation.snapshot() == snap


def test_a_model_whose_files_sit_in_its_own_blobs_folder_is_found(tmp_path, monkeypatch):
    repo, snap = _model(tmp_path / "hub", tmp_path / "hub" / "models--Systran--faster-whisper-tiny.en" / "blobs")
    monkeypatch.setattr(dictation, "CACHE", repo)
    assert dictation.snapshot() == snap


def test_a_model_file_linked_from_outside_the_hub_is_refused(tmp_path, monkeypatch):
    repo, _ = _model(tmp_path / "hub", tmp_path / "elsewhere")
    monkeypatch.setattr(dictation, "CACHE", repo)
    assert dictation.snapshot() is None


def test_a_dictation_failure_is_logged_without_the_audio(monkeypatch, caplog):
    def boom(pcm):
        raise ValueError("Offline model unavailable")
    monkeypatch.setattr(dictation, "transcribe", boom)
    c = client(monkeypatch)
    verify(c)
    with caplog.at_level("WARNING", logger="uvicorn.error"):
        got = c.post("/demo/dictate", json=audio(b"\0" * 6400))
    assert got.status_code == 503 and "type your question" in got.json()["detail"]
    assert "dictation failed: ValueError: Offline model unavailable" in caplog.text
    assert "AAAA" not in caplog.text
