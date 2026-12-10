#!/usr/bin/env bash
# Keeps the HomeSaldo demo and website in LXC 103 up to date from GitHub.
#
# Runs on the Proxmox host (cron, every 15 minutes), because LXC 103 itself may not go out.
#   - A new HomeSaldo release: put it in the demo and restart its Home Assistant.
#   - A change in website/site on GitHub: put the new website in place (nginx serves it at once).
# Only files are copied into the container; nothing from GitHub runs on the host.
# The demo's own configuration (guard, playground, users) is left alone on purpose.
set -euo pipefail

CT="${HOMESALDO_CT:-103}"
REPO="sanderlv/homesaldo"
STATE=/var/lib/homesaldo-sync
mkdir -p "$STATE"
log() { echo "$(date '+%F %T') $*"; }

# One run at a time.
exec 9>"$STATE/lock"
flock -n 9 || exit 0

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# 1. The integration: the latest release against the version in the demo.
tag=$(curl -fsSLI -o /dev/null -w '%{url_effective}' "https://github.com/$REPO/releases/latest" | sed 's|.*/tag/||')
have=$(pct exec "$CT" -- cat /opt/homesaldo/demo/config/custom_components/homesaldo/manifest.json 2>/dev/null \
  | grep -o '"version": *"[^"]*"' | sed 's/.*"\([^"]*\)"$/v\1/' || true)
if [[ "$tag" =~ ^v[0-9] ]] && [ "$tag" != "$have" ]; then
  curl -fsSL "https://github.com/$REPO/archive/refs/tags/$tag.tar.gz" | tar xz -C "$tmp"
  tar czf "$tmp/integration.tgz" -C "$tmp"/homesaldo-*/custom_components homesaldo
  pct push "$CT" "$tmp/integration.tgz" /tmp/homesaldo-integration.tgz
  pct exec "$CT" -- sh -c '
    set -e
    cd /opt/homesaldo/demo/config
    mkdir -p custom_components
    rm -rf custom_components/homesaldo.new
    mkdir custom_components/homesaldo.new
    tar xzf /tmp/homesaldo-integration.tgz -C custom_components/homesaldo.new --strip-components=1
    rm -rf custom_components/homesaldo
    mv custom_components/homesaldo.new custom_components/homesaldo
    rm -f /tmp/homesaldo-integration.tgz
    cd /opt/homesaldo && docker compose restart homeassistant >/dev/null 2>&1'
  log "HomeSaldo ${have:-none} -> $tag in the demo"
  rm -rf "$tmp"/homesaldo-*
fi

# 2. The website: the last commit that changed website/site against the one in place.
sha=$(curl -fsSL "https://api.github.com/repos/$REPO/commits?path=website/site&per_page=1" \
  | grep -o '"sha": *"[0-9a-f]\{40\}"' | head -1 | grep -o '[0-9a-f]\{40\}' || true)
have=$(cat "$STATE/site" 2>/dev/null || true)
if [ -n "$sha" ] && [ "$sha" != "$have" ]; then
  curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$sha" | tar xz -C "$tmp" --wildcards '*/website/site/*'
  tar czf "$tmp/site.tgz" -C "$tmp"/homesaldo-*/website site
  pct push "$CT" "$tmp/site.tgz" /tmp/homesaldo-site.tgz
  # Replace the contents, not the folder: nginx has the folder itself mounted.
  pct exec "$CT" -- sh -c '
    set -e
    cd /opt/homesaldo
    rm -rf site.new
    mkdir site.new
    tar xzf /tmp/homesaldo-site.tgz -C site.new --strip-components=1
    test -s site.new/index.html
    mkdir -p site
    find site -mindepth 1 -delete
    cp -a site.new/. site/
    rm -rf site.new /tmp/homesaldo-site.tgz'
  echo "$sha" > "$STATE/site"
  log "Website ${sha:0:7}"
fi
