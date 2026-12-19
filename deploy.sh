#!/usr/bin/env bash
# Run in Google Cloud Shell from the repository root:  bash deploy.sh
# Asks for one demo password, makes the session secret and password hashes there, and deploys.
# Nothing secret is written to the repository.
set -euo pipefail

SERVICE=${SERVICE:-fde-academy-hackathon-ragnarok}
REGION=${REGION:-asia-south1}

if [ "${AUTO_PASSWORD:-}" = 1 ]; then
  # Made here and kept only in your Cloud Shell home; read it with: cat ~/lanesure-demo-password.txt
  PW=$(python3 -c 'import secrets; print(secrets.token_urlsafe(12))')
  (umask 077; printf '%s\n' "$PW" > "$HOME/lanesure-demo-password.txt")
  echo "Demo password saved to ~/lanesure-demo-password.txt"
else
  read -rsp "Choose a password for the demo staff and CXO logins (8+ characters): " PW; echo
  [ "${#PW}" -ge 8 ] || { echo "Too short."; exit 1; }
fi

ENV_FILE=$(mktemp)
trap 'rm -f "$ENV_FILE"' EXIT
PW="$PW" python3 - > "$ENV_FILE" <<'EOF'
import hashlib, json, os, secrets

password = os.environ["PW"].encode()

def hashed():
    salt = os.urandom(16)
    return "pbkdf2$200000$%s$%s" % (salt.hex(), hashlib.pbkdf2_hmac("sha256", password, salt, 200000).hex())

accounts = {
    "exec1": {"user_id": "ST-003", "password_hash": hashed()},
    "manager1": {"user_id": "ST-031", "password_hash": hashed()},
    "cxo": {"stakeholder": "CXO", "password_hash": hashed()},
}
print("DESK_MODE: public")
print("DEMO_COOKIE_SECURE: '1'")
print("DEMO_SESSION_SECRET: '%s'" % secrets.token_urlsafe(32))
print("DEMO_ACCOUNTS: '%s'" % json.dumps(accounts))
EOF

gcloud run deploy "$SERVICE" --source . --region "$REGION" --allow-unauthenticated \
  --memory 2Gi --cpu 2 --max-instances 1 --env-vars-file "$ENV_FILE" --quiet

URL=$(gcloud run services describe "$SERVICE" --region "$REGION" --format 'value(status.url)')
echo
echo "Website: $URL    Staff: $URL/staff    API: $URL/ask"
echo "Logins: exec1, manager1, cxo"
