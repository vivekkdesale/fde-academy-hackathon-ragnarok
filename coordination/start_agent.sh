#!/bin/sh
# usage: coordination/start_agent.sh BA|SA|DEV|REV|QA|DE|GTM [--resume]   (run from the PM terminal)
set -eu
ROLE=$1; ROOT=$(cd "$(dirname "$0")/.." && pwd); PM=${HC_TERMINAL_ID:?run inside Herdr}
D=$HOME/.ragnarok-agents; mkdir -p "$D"; NAME=ragnarok-$(echo "$ROLE" | tr A-Z a-z)
python3 -I - "$ROLE" "$ROOT" "$PM" "$D/$ROLE.json" <<'PY'
import json,sys
role,root,pm,out=sys.argv[1:]
own={"BA":["business"],"SA":["architecture","DECISIONS.md"],"DEV":[],"REV":["reviews"],"QA":["evaluations","eval"],"DE":["discovery"],"GTM":["gtm"]}[role]+["handovers"]
p=lambda s:"Edit(/"+root+"/"+s+")"
allow=[p(o if o.endswith(".md") else o+"/**") for o in own]
allow+=[f"Bash(hc send {pm} *)"]
deny=[p(x) for x in ("coordination/**","agents/**","AGENTS.md","data/**","scenarios/**","hackathon/**","tools/**","app/**","README.md")]
import re
if role=="DEV" and re.search(r"^\|.*APPROVE G4 TASK-",open(root+"/coordination/APPROVALS.md").read(),re.M):
    allow+=[p("app/**"),p("tests/**")]; deny.remove(p("app/**"))
else:
    deny.append(p("tests/**")) if role=="DEV" else None
deny+=["Agent","Read(/"+root+"/app/.env)"]+[f"Bash({c}:*)" for c in ("git push","git commit","git reset","git rebase","git checkout","git clean","rm","gcloud","pip install","npm install")]
if role in ("DEV","REV","QA","DE","GTM"): deny+=["WebFetch","WebSearch"]
json.dump({"permissions":{"allow":allow,"deny":deny}},open(out,"w"),indent=1)
PY
IDF=$D/$ROLE.session
if [ "${2:-}" = "--resume" ]; then set -- --resume "$(cat "$IDF")"
else uuidgen | tr A-Z a-z > "$IDF"; set -- --session-id "$(cat "$IDF")"; fi
MSG="You are the $ROLE agent. PM terminal id: $PM. Use the Read tool (never shell commands) to read AGENTS.md, agents/$ROLE.md and coordination/STATUS.md; a missing file is fine. Then run this single command: hc send $PM \"READY $ROLE: owns <paths>; never <two key restrictions>\" and stop."
hc run --bg --name "$NAME" --cwd "$ROOT" --outlive-parent --keep -- claude -n "RAGnarok-$ROLE" "$@" \
  --settings "$D/$ROLE.json" --permission-mode manual --strict-mcp-config "$MSG"
