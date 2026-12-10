#!/usr/bin/env bash
# Saves the demo as it is now as the clean copy that the nightly reset goes back to.
# Run it once after the setup, and again after every change you want to keep.
set -euo pipefail
cd /opt/homesaldo
docker compose stop homeassistant
rm -rf clean
mkdir -p clean
cp -a demo/config/.storage clean/.storage
docker compose start homeassistant
echo "Clean copy saved."
