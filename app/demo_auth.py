"""Local demo account provisioning and short-lived, process-local browser sessions."""
import hashlib
import hmac
import json
import os
import re
import secrets
import stat
import time
from collections import deque
from pathlib import Path
from threading import Lock

import access
import db

CONFIG = Path(__file__).resolve().parent / ".venv" / "demo-accounts.json"
TTL = 1800
COOKIE = "desk_session"
_sessions = {}
ACCOUNT_LIMIT = 12
PROCESS_LIMIT = 120
_attempts = deque()
_lock = Lock()


def derive(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=3, maxmem=67108864)


def account(user_id, password):
    if not re.fullmatch(r"(?:CU-\d{5}|ST-\d{3})", user_id) or not 14 <= len(password) <= 256:
        raise ValueError("Use a directory ID and a passphrase of 14 to 256 characters.")
    salt = secrets.token_bytes(16)
    return {"id": user_id, "salt": salt.hex(), "hash": derive(password, salt).hex()}


def directory(data_dir, user_id):
    if user_id.startswith("CU-"):
        return access.resolve(data_dir, user_id, "customer")
    staff = db.staff(data_dir, user_id)
    if staff and staff["role"] in access.STAFF_ROLES:
        return {"id": user_id, "role": staff["role"]}
    return None


def accounts():
    try:
        if CONFIG.parent.is_symlink() or CONFIG.is_symlink():
            return {}
        with CONFIG.open("rb") as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or info.st_mode & 0o077 or info.st_size > 65536):
                return {}
            entries = json.load(stream)
        for name, row in entries.items():
            if not (re.fullmatch(r"[a-z0-9_-]{3,32}", name)
                    and re.fullmatch(r"(?:CU-\d{5}|ST-\d{3})", row["id"])
                    and re.fullmatch(r"[a-f0-9]{32}", row["salt"])
                    and re.fullmatch(r"[a-f0-9]{128}", row["hash"])):
                return {}
        return entries
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return {}


def revoke(token):
    with _lock:
        _sessions.pop(token, None)


def _prune(now):
    for token, session in list(_sessions.items()):
        if session["until"] <= now:
            del _sessions[token]


def login(name, password, data_dir, previous):
    entries = accounts()
    if not entries:
        return None
    now = time.monotonic()
    with _lock:
        while _attempts and _attempts[0][0] <= now - 60:
            _attempts.popleft()
        if len(_attempts) >= PROCESS_LIMIT:
            return None
        if sum(alias == name for _, alias in _attempts) >= ACCOUNT_LIMIT:
            return None
        _attempts.append((now, name))
    row = entries.get(name)
    sample = row or next(iter(entries.values()))
    match = hmac.compare_digest(derive(password, bytes.fromhex(sample["salt"])).hex(), sample["hash"])
    if not row or not match:
        return None
    caller = directory(data_dir, row["id"])
    if not caller:
        return None
    token = secrets.token_urlsafe(32)
    with _lock:
        _prune(now)
        _sessions.pop(previous, None)
        if len(_sessions) >= 128:
            del _sessions[next(iter(_sessions))]
        _sessions[token] = dict(name=name, caller=caller, row=row, until=now + TTL,
                                binding=secrets.token_urlsafe(24), root=data_dir)
    return token


def current(token, data_dir):
    with _lock:
        _prune(time.monotonic())
        session = _sessions.get(token)
    if not session:
        return None
    if (session["root"] != data_dir or accounts().get(session["name"]) != session["row"]
            or directory(data_dir, session["caller"]["id"]) != session["caller"]):
        revoke(token)
        return None
    return session


def provision():
    import getpass
    import sys
    import tempfile

    if not sys.stdin.isatty() or CONFIG.parent.is_symlink():
        raise SystemExit("Run interactively with a private local directory.")
    name = input("Demo alias (lowercase letters, digits, _ or -): ").strip()
    uid = input("Fictional directory ID: ").strip()
    root = os.environ.get("DATA_DIR", str(CONFIG.parents[2] / "data"))
    if not re.fullmatch(r"[a-z0-9_-]{3,32}", name) or not directory(root, uid):
        raise SystemExit("Invalid alias or unsupported directory account.")
    entries = accounts()
    if CONFIG.exists() and not entries:
        raise SystemExit("Check the existing configuration and permissions first.")
    password = getpass.getpass("New demo passphrase (14–256 characters): ")
    if password != getpass.getpass("Confirm passphrase: ") or not 14 <= len(password) <= 256:
        raise SystemExit("Passphrases must match and meet the length requirement.")
    entries[name] = account(uid, password)
    CONFIG.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=CONFIG.parent, delete=False) as stream:
        json.dump(entries, stream)
    os.replace(stream.name, CONFIG)


if __name__ == "__main__":
    provision()
