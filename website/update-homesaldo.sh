#!/usr/bin/env bash
# Puts the latest HomeSaldo release from GitHub in the demo, then restarts the demo.
# Use --no-restart to only download.
set -euo pipefail
cd /opt/homesaldo

tag=$(curl -fsSLI -o /dev/null -w '%{url_effective}' https://github.com/sanderlv/homesaldo/releases/latest | sed 's|.*/tag/||')
echo "Latest HomeSaldo release: $tag"
tmp=$(mktemp -d)
curl -fsSL "https://github.com/sanderlv/homesaldo/archive/refs/tags/${tag}.tar.gz" | tar xz -C "$tmp"
mkdir -p demo/config/custom_components
rm -rf demo/config/custom_components/homesaldo
cp -r "$tmp"/homesaldo-*/custom_components/homesaldo demo/config/custom_components/
rm -rf "$tmp"

if [ "${1:-}" != "--no-restart" ]; then
  docker compose restart homeassistant
fi
