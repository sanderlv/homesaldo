#!/usr/bin/env bash
# Puts the demo back to the saved clean copy: settings, users and HomeSaldo as they were,
# history and everything visitors changed gone. Runs every night at 04:00.
set -euo pipefail
cd /opt/homesaldo
if [ ! -d clean/.storage ]; then
  echo "$(date) no clean copy yet: run save-clean-demo.sh first"
  exit 1
fi
docker compose stop homeassistant
rm -rf demo/config/.storage
cp -a clean/.storage demo/config/.storage
rm -f demo/config/home-assistant_v2.db demo/config/home-assistant_v2.db-shm demo/config/home-assistant_v2.db-wal
docker compose start homeassistant
echo "$(date) demo reset"
