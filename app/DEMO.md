# Hackathon demo access

Use the project environment from the repository root. Use fictional accounts from the supplied directory only. Never use a personal password. Keep the local credential directory out of archives, images and source control.

## Local browser

Run `.venv/bin/python app/demo_auth.py` interactively. Choose a demo alias and a supported directory ID. Enter a unique passphrase twice at the hidden prompts. Reusing an alias rotates that account. The tool derives a salted scrypt hash and writes a private file under the Git-ignored `app/.venv/` directory. Removing an account or rotating its hash invalidates its sessions on the next request. Provision one account at a time.

Run `DESK_MODE=demo .venv/bin/python app/app.py` and visit http://127.0.0.1:8000. Missing, invalid or permissive account files prevent login. The browser posts questions without an identity. A random HttpOnly SameSite cookie and a session-bound request header identify the session. Sessions expire after 30 minutes or server restart. Sign out when finished. Use one account per browser profile. HTTP loopback is for a trusted local machine only.

## Local scorer

Stop the browser server and run `DESK_MODE=scorer .venv/bin/python app/app.py` on an isolated trusted machine. This mode accepts the official signed-in caller JSON at POST /ask and validates directory roles. It disables browser pages and rejects browser-originated requests. Local processes can assert caller identities in this mode. Never expose the scorer through a proxy, tunnel or shared network. Use `DESK_MODE=scorer` for the official evaluation suite.

## Future secure mode

Deployment is not authorised. The separate `DESK_MODE=secure` mode requires HTTPS and a Secure host-only cookie. It never enables the scorer. Unknown modes deny access. A future deployment needs approved TLS termination and trusted host/proxy settings, separately managed credentials, per-client abuse controls and shared session storage for multiple workers. Never ship the local credential file. Current sessions and login limits (12 attempts per alias and 120 across the process per minute) are local to one process.


## Offline voice

Dictation is available only in local demo mode with the cached English model and a browser supporting microphone capture and AudioWorklet. Use the loopback address on the same computer. The browser sends up to 20 seconds of PCM to the authenticated loopback server. Audio is processed in memory and never sent to a speech provider. Review the transcript before submitting. If unavailable, type the question. Secure and scorer modes do not offer dictation.
