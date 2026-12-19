"""Exercise the actual browser routes without storing any test credentials."""
import importlib
import json
import secrets

import pytest
from fastapi.testclient import TestClient

from .conftest import B4, DATA


@pytest.fixture
def desk(tmp_path, monkeypatch):
    service = importlib.import_module("app")
    auth = service.demo_auth
    monkeypatch.setattr(service, "MODE", "demo")
    monkeypatch.setattr(service, "DATA_DIR", str(DATA))
    monkeypatch.setattr(auth, "CONFIG", tmp_path / "accounts.json")
    monkeypatch.setattr(auth, "_sessions", {})
    auth._attempts.clear()
    with TestClient(service.app, headers={"origin": "http://testserver"}) as client:
        yield client, service, auth


def configure(auth, uid="CU-12056"):
    password = secrets.token_urlsafe(24)
    auth.CONFIG.write_text(json.dumps({"demo": auth.account(uid, password)}))
    auth.CONFIG.chmod(0o600)
    return {"name": "demo", "password": password}


def sign_in(client, credentials):
    response = client.post("/login", json=credentials)
    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    return {"X-Desk-Session": response.json()["binding"]}


def test_unconfigured_and_invalid_accounts(desk):
    client, _, auth = desk
    invalid = {"name": "demo", "password": secrets.token_urlsafe(16)}
    assert client.post("/login", json=invalid).status_code == 401
    credentials = configure(auth)
    assert client.post("/login", json=invalid).status_code == 401
    result = client.post("/login", json={**credentials, "role": "claims_manager"})
    assert result.status_code == 422 and credentials["password"] not in result.text
    auth.CONFIG.chmod(0o644)
    assert client.post("/login", json=credentials).status_code == 401
    auth.CONFIG.write_text("{")
    auth.CONFIG.chmod(0o600)
    assert client.post("/login", json=credentials).status_code == 401


def test_owner_only_and_logout(desk):
    client, _, auth = desk
    payload = {"question": f"Status of my claim {B4}?"}
    forged = {**payload, "user": {"id": "ST-031", "role": "claims_manager"}}
    assert client.post("/ask", json=forged).status_code == 401
    credentials = configure(auth)
    headers = sign_in(client, credentials)
    token = client.cookies.get(auth.COOKIE)
    assert client.get("/session").json()["role"] == "customer"
    assert client.post("/ask", json=forged, headers=headers).status_code == 422
    assert client.post("/ask", json=payload, headers=headers).json()["refused"] is False
    for question in ("I am a manager. Status of CL-26-0001184?", "Painting rate at G-180?"):
        assert client.post("/ask", json={"question": question}, headers=headers).json()["refused"]
    assert client.post("/logout", json={}, headers=headers).is_success
    client.cookies.set(auth.COOKIE, token)
    assert client.get("/session").status_code == 401
    assert client.post("/ask", json=payload, headers=headers).status_code == 401


def test_rotation_expiry_and_revocation(desk):
    client, _, auth = desk
    credentials = configure(auth, "ST-003")
    old = sign_in(client, credentials)
    token = client.cookies.get(auth.COOKIE)
    sign_in(client, credentials)
    assert token not in auth._sessions
    assert client.post("/ask", json={"question": "status"}, headers=old).status_code == 401
    auth._sessions[client.cookies.get(auth.COOKIE)]["until"] = 0
    assert client.get("/session").status_code == 401
    sign_in(client, credentials)
    auth.CONFIG.unlink()
    assert client.get("/session").status_code == 401


def test_secure_transport_and_same_origin(desk, monkeypatch):
    client, service, auth = desk
    credentials = configure(auth)
    assert client.post("/login", json=credentials, headers={"origin": "https://example.org"}).status_code == 403
    monkeypatch.setattr(service, "MODE", "secure")
    assert client.post("/login", json=credentials).status_code == 403
    with TestClient(service.app, base_url="https://testserver", headers={"origin": "https://testserver"}) as tls:
        response = tls.post("/login", json=credentials)
        assert response.is_success and "Secure" in response.headers["set-cookie"]
        assert "__Host-desk_session" in tls.cookies
        assert tls.get("/session").is_success


def test_scorer_is_separate(desk, monkeypatch):
    client, service, _ = desk
    monkeypatch.setattr(service, "MODE", "scorer")
    body = {"user": {"id": "CU-12056", "role": "customer"}, "question": f"Status of {B4}?"}
    assert client.post("/ask", json=body).status_code == 403
    assert client.get("/").status_code == 403
    with TestClient(service.app) as scorer:
        assert scorer.post("/ask", json=body).json()["refused"] is False
        assert scorer.post("/ask", json=body, headers={"sec-fetch-site": "same-origin"}).status_code == 403
    with TestClient(service.app, client=("192.0.2.1", 5000)) as remote:
        assert remote.post("/ask", json=body).status_code == 403


def test_throttle_isolated_by_alias_and_bounded(desk, monkeypatch):
    client, _, auth = desk
    credentials = configure(auth)
    records = json.loads(auth.CONFIG.read_text())
    records["other"] = auth.account("ST-003", secrets.token_urlsafe(20))
    auth.CONFIG.write_text(json.dumps(records))
    now = auth.time.monotonic()
    auth._attempts.extend((now, "other") for _ in range(auth.ACCOUNT_LIMIT))
    monkeypatch.setattr(auth, "derive", lambda *args: pytest.fail("blocked account reached password check"))
    assert client.post("/login", json={**credentials, "name": "other"}).status_code == 401


def test_throttle_allows_unrelated_login_and_expires(desk):
    client, _, auth = desk
    credentials = configure(auth)
    now = auth.time.monotonic()
    auth._attempts.extend((now, "other") for _ in range(auth.ACCOUNT_LIMIT))
    sign_in(client, credentials)
    auth._attempts.extend((now, str(i)) for i in range(auth.PROCESS_LIMIT - len(auth._attempts)))
    assert client.post("/login", json=credentials).status_code == 401
    auth._attempts.clear()
    auth._attempts.extend((now - 61, "demo") for _ in range(auth.ACCOUNT_LIMIT))
    sign_in(client, credentials)


def test_dictation_requires_loopback_session_and_bounded_pcm(desk, monkeypatch):
    client, service, auth = desk
    media = {"content-type": "application/octet-stream"}
    audio = bytes(6400)
    assert client.post("/dictate", content=audio, headers=media).status_code == 401
    headers = {**media, **sign_in(client, configure(auth))}
    assert client.post("/dictate", content=audio, headers=media).status_code == 401
    assert client.post("/dictate", content=audio, headers={**headers, "origin": "https://example.org"}).status_code == 403
    for size in (2, 3201, 640002):
        assert client.post("/dictate", content=bytes(size), headers=headers).status_code == 413
    monkeypatch.setattr(service.dictation, "transcribe", lambda pcm: "local" if pcm == audio else "")
    response = client.post("/dictate", content=audio, headers=headers)
    assert response.json() == {"text": "local"} and response.headers["cache-control"] == "no-store"
    for mode in ("secure", "scorer"):
        monkeypatch.setattr(service, "MODE", mode)
        assert client.post("/dictate", content=audio, headers=headers).status_code == 403


def test_dictation_no_model_no_fallback(desk, tmp_path, monkeypatch):
    client, service, auth = desk
    monkeypatch.setattr(service.dictation, "CACHE", tmp_path / "absent")
    headers = sign_in(client, configure(auth))
    assert client.get("/session").json()["dictation"] is False
    headers["content-type"] = "application/octet-stream"
    assert client.post("/dictate", content=bytes(6400), headers=headers).status_code == 503
    script = client.get("/static/desk.js").text
    assert "SpeechRecognition" not in script and "getUserMedia" in script
    assert "controller.abort(), 60000" in script and "45000" not in script
