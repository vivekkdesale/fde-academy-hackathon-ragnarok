"""Run from the project root with the existing Playwright installation on NODE_PATH."""
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
os.environ["DESK_MODE"] = "demo"
os.environ["DATA_DIR"] = str(ROOT / "data")
import app
import demo_auth


def run():
    with tempfile.TemporaryDirectory() as folder, socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        demo_auth.CONFIG = Path(folder) / "accounts.json"
        password = secrets.token_urlsafe(32)
        demo_auth.CONFIG.touch(mode=0o600)
        demo_auth.CONFIG.write_text(json.dumps({"browser": demo_auth.account("CU-12056", password)}))
        # Synthetic, non-personal speech for Chrome's simulated microphone.
        wav = Path(folder) / "speech.wav"
        subprocess.run(["/usr/bin/say", "-o", str(wav), "--data-format=LEI16@16000",
                        "What is the status of my insurance claim?"], check=True)
        server = uvicorn.Server(uvicorn.Config(app.app, proxy_headers=False, access_log=False, log_level="error"))
        worker = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        worker.start()
        try:
            subprocess.run(["node", str(ROOT / "tests" / "desk_login.cjs"), str(port), str(wav)],
                           input=password, text=True, timeout=90, check=True)
        finally:
            server.should_exit = True
            worker.join(5)


if __name__ == "__main__":
    run()
