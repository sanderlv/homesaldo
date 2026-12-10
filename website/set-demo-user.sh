#!/usr/bin/env bash
# Lets visitors in as the Demo user: puts the ID of the user named "Demo" in configuration.yaml
# and secrets.yaml, and restarts the demo. Run it once, after you made the Demo user (not an administrator).
set -euo pipefail
cd /opt/homesaldo

id=$(docker exec homesaldo-demo python3 -c '
import json
users = json.load(open("/config/.storage/auth"))["data"]["users"]
demo = [u for u in users if u["name"] == "Demo" and not u["system_generated"]]
if len(demo) != 1:
    raise SystemExit("Make exactly one user named Demo first")
if "system-admin" in demo[0]["group_ids"]:
    raise SystemExit("The Demo user must not be an administrator")
print(demo[0]["id"])
')

sed -i -E "s/^(          - )[0-9a-f]{32}$/\1${id}/" demo/config/configuration.yaml
# The demo guard (packages/demo_guard.yaml) reads the same ID from secrets.yaml.
printf 'demo_user_id: %s\n' "$id" > demo/config/secrets.yaml
grep -c "$id" demo/config/configuration.yaml > /dev/null
docker compose restart homeassistant
echo "Visitors now log in as Demo (${id})."
