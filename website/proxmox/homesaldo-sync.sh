#!/usr/bin/env bash
# Keeps the HomeSaldo demo and website in LXC 103 up to date from GitHub.
#
# Runs on the Proxmox host (cron, every 15 minutes), because LXC 103 itself may not go out.
#   - The container's way out must be closed. Found open? It is closed again, with an alert.
#   - A new HomeSaldo release: put it in the demo and restart its Home Assistant.
#   - A change in website/site on GitHub: put the new website in place (nginx serves it at once).
#   - Every night at 03:00: updates for the container itself (apt, Docker included) and newer
#     Home Assistant and nginx images. Only the downloading happens with the door open, for at
#     most 5 minutes; installing happens after it is closed again.
#     Run with --images to do that now (for example after a security update).
# Every change to the demo's Home Assistant has a way back: it is stopped, its configuration is
# copied, the change is made and it is started and checked. Was it fine before and is it not
# after, then the configuration and the version go back as they were, and that version or
# release is skipped until there is a newer one. The failed configuration stays in
# demo/config.failed to look at.
# Problems are logged; with a URL in /var/lib/homesaldo-sync/webhook they are also sent there
# (JSON {"message": ...}, at most once a day per problem), for example to a Home Assistant webhook.
# Only files are copied into the container; nothing from GitHub runs on the host.
# The demo's own configuration (guard, playground, users) is left alone on purpose.
set -euo pipefail
# cron gives only /usr/bin:/bin, and pct lives in /usr/sbin.
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
# The host's language setting goes along into the container, which lacks it (perl warnings from apt).
export LC_ALL=C

# A run may take at most 30 minutes, so a hang can never block the runs after it.
if [ -z "${HOMESALDO_SYNC_TIMED:-}" ]; then
  HOMESALDO_SYNC_TIMED=1 exec timeout 1800 bash "$0" "$@"
fi

CT="${HOMESALDO_CT:-103}"
REPO="sanderlv/homesaldo"
HA=ghcr.io/home-assistant/home-assistant
STATE=/var/lib/homesaldo-sync
mkdir -p "$STATE"
# Lines in the demo's log that mean that something it needs did not start.
BAD="Setup failed for |Error during setup of component|Invalid config for|Setup of package|Error setting up entry|Unable to prepare setup for platform|recovery mode"
PING='import urllib.request as u; u.urlopen("http://127.0.0.1:8123/manifest.json", timeout=5)'

log() { echo "$(date '+%F %T') $*"; }

# A problem: always in the log, and to the webhook (if there is one) at most once a day.
alert() {
  log "PROBLEM: $*"
  local url key
  url=$(cat "$STATE/webhook" 2>/dev/null || true)
  [ -n "$url" ] || return 0
  key="$(date +%F) $(printf '%s' "$*" | md5sum | cut -c1-12)"
  grep -qxF "$key" "$STATE/alerted" 2>/dev/null && return 0
  { grep "^$(date +%F) " "$STATE/alerted" 2>/dev/null || true; echo "$key"; } > "$STATE/alerted.new"
  mv "$STATE/alerted.new" "$STATE/alerted"
  curl -fsS --max-time 15 -H 'Content-Type: application/json' \
    -d "{\"message\": \"HomeSaldo demo: $*\"}" "$url" >/dev/null 2>&1 || log "could not send the alert"
}

# A command in the container, as root.
ct() { pct exec "$CT" -- sh -c "$1"; }

# One run at a time.
exec 9>"$STATE/lock"
flock -n 9 || exit 0
tmp=$(mktemp -d)

# The container's way out.
FW="/nodes/$(hostname)/lxc/$CT/firewall/options"
fw_out() {
  pvesh get "$FW" --output-format json 2>/dev/null \
    | grep -o '"policy_out" *: *"[A-Z]*"' | grep -o '[A-Z]*"$' | tr -d '"' || true
}
close_fw() {
  [ "$(fw_out)" = DROP ] && return 0
  pvesh set "$FW" --policy_out DROP && [ "$(fw_out)" = DROP ] && return 0
  alert "could not close the firewall of container $CT: close it yourself (output policy DROP)"
  return 1
}
trap 'close_fw || true; rm -rf "$tmp"' EXIT

# Is the demo's Home Assistant up, with nothing in its log since $1 (a time) that means trouble?
ha_ok() {
  pct exec "$CT" -- docker exec homesaldo-demo python3 -c "$PING" >/dev/null 2>&1 || return 1
  local logs
  logs=$(pct exec "$CT" -- docker logs --since "$1" homesaldo-demo 2>&1) || return 1
  ! grep -Eq "$BAD" <<<"$logs"
}

# After a start at $1: wait until it answers (at most 5 minutes), give the integrations time, check.
ha_started_ok() {
  for _ in $(seq 60); do
    if pct exec "$CT" -- docker exec homesaldo-demo python3 -c "$PING" >/dev/null 2>&1; then
      sleep 90
      ha_ok "$1"
      return
    fi
    sleep 5
  done
  return 1
}

# Change the demo's Home Assistant with a way back.
#   $1 what it is (for the log), $2 the change and $3 how to undo it outside the configuration
#   (both run in /opt/homesaldo in the container).
# Returns 0 when it went well (or the demo had errors before it too), 1 when it went back
# because of the change, and 2 when the change itself could not be made.
change_ha() {
  local what=$1 change=$2 undo=$3 was_ok="" changed="" started since
  started=$(pct exec "$CT" -- docker inspect -f '{{.State.StartedAt}}' homesaldo-demo 2>/dev/null || true)
  if [ -n "$started" ] && ha_ok "$started"; then was_ok=1; fi
  if ! ct 'cd /opt/homesaldo && docker compose stop homeassistant >/dev/null 2>&1 &&
           mkdir -p backup && tar czf backup/config.tgz.new -C demo/config . &&
           mv backup/config.tgz.new backup/config.tgz'; then
    ct 'cd /opt/homesaldo && docker compose up -d homeassistant >/dev/null 2>&1' || true
    alert "$what: could not make a backup first, so nothing changed"
    return 2
  fi
  since=$(date +%s)
  if ct "cd /opt/homesaldo && $change"; then
    changed=1
    ct 'cd /opt/homesaldo && docker compose up -d homeassistant >/dev/null 2>&1' || true
    if ha_started_ok "$since"; then log "$what"; return 0; fi
    if [ -z "$was_ok" ]; then
      alert "$what, but the demo had errors before it as well: look at it yourself"
      return 0
    fi
  fi
  # Back as it was. The backup is unpacked first, so the configuration folder is never empty
  # (an empty one would offer anyone the onboarding of a new Home Assistant).
  ct 'cd /opt/homesaldo && docker compose stop homeassistant >/dev/null 2>&1;
      rm -rf demo/config.restore && mkdir demo/config.restore &&
      tar xzf backup/config.tgz -C demo/config.restore &&
      rm -rf demo/config.failed && mv demo/config demo/config.failed &&
      mv demo/config.restore demo/config' || true
  ct "cd /opt/homesaldo && $undo" || true
  since=$(date +%s)
  ct 'cd /opt/homesaldo && docker compose up -d homeassistant >/dev/null 2>&1' || true
  if ha_started_ok "$since"; then
    alert "$what did not work, so the demo went back to how it was (the failed configuration is in demo/config.failed)"
  else
    alert "$what did not work, and going back did not help either: look at it yourself"
  fi
  if [ -n "$changed" ]; then return 1; fi
  return 2
}

newer() { [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | tail -1)" = "$1" ]; }

# 0. The way out must be closed: it may be open after a crash or a reboot in the middle of the night
#    step, or by hand. And closed must really mean closed (the firewall can be off elsewhere).
if [ "$(fw_out)" != DROP ]; then
  if close_fw; then alert "the firewall of container $CT was open; it is closed again"; fi
elif pct exec "$CT" -- timeout 3 bash -c 'exec 3<>/dev/tcp/1.1.1.1/443' >/dev/null 2>&1; then
  alert "container $CT can reach the internet although its firewall says closed: check that the firewall is on for the datacenter, the container and its network card"
fi

# 1. The integration: the latest release against the version in the demo.
#    A release that had to be undone is skipped until there is a newer one.
tag=$(curl -fsSLI --max-time 60 -o /dev/null -w '%{url_effective}' "https://github.com/$REPO/releases/latest" \
  | sed 's|.*/tag/||' || true)
have=$(pct exec "$CT" -- cat /opt/homesaldo/demo/config/custom_components/homesaldo/manifest.json 2>/dev/null \
  | grep -o '"version": *"[^"]*"' | sed 's/.*"\([^"]*\)"$/v\1/' || true)
if [[ "$tag" =~ ^v[0-9] ]] && [ "$tag" != "$have" ] && [ "$tag" != "$(cat "$STATE/bad-release" 2>/dev/null)" ]; then
  if ! { curl -fsSL --max-time 300 "https://github.com/$REPO/archive/refs/tags/$tag.tar.gz" | tar xz -C "$tmp" &&
         tar czf "$tmp/integration.tgz" -C "$tmp"/homesaldo-*/custom_components homesaldo &&
         pct push "$CT" "$tmp/integration.tgz" /tmp/homesaldo-integration.tgz; }; then
    log "could not fetch HomeSaldo $tag; trying again next time"
    rc=2
  else
    rc=0
    change_ha "HomeSaldo ${have:-none} -> $tag in the demo" '
      cd demo/config && mkdir -p custom_components &&
      rm -rf custom_components/homesaldo.new && mkdir custom_components/homesaldo.new &&
      tar xzf /tmp/homesaldo-integration.tgz -C custom_components/homesaldo.new --strip-components=1 &&
      rm -rf custom_components/homesaldo && mv custom_components/homesaldo.new custom_components/homesaldo &&
      rm -f /tmp/homesaldo-integration.tgz' ':' || rc=$?
  fi
  case $rc in 0) rm -f "$STATE/bad-release" ;; 1) echo "$tag" > "$STATE/bad-release" ;; esac
  rm -rf "$tmp"/homesaldo-*
fi

# 2. The website: the last commit that changed website/site against the one in place.
sha=$(curl -fsSL --max-time 60 "https://api.github.com/repos/$REPO/commits?path=website/site&per_page=1" \
  | grep -o '"sha": *"[0-9a-f]\{40\}"' | head -1 | grep -o '[0-9a-f]\{40\}' || true)
have=$(cat "$STATE/site" 2>/dev/null || true)
if [ -n "$sha" ] && [ "$sha" != "$have" ]; then
  # Replace the contents, not the folder: nginx has the folder itself mounted.
  if curl -fsSL --max-time 300 "https://codeload.github.com/$REPO/tar.gz/$sha" | tar xz -C "$tmp" --wildcards '*/website/site/*' &&
     tar czf "$tmp/site.tgz" -C "$tmp"/homesaldo-*/website site &&
     pct push "$CT" "$tmp/site.tgz" /tmp/homesaldo-site.tgz &&
     ct '
    set -e
    cd /opt/homesaldo
    rm -rf site.new
    mkdir site.new
    tar xzf /tmp/homesaldo-site.tgz -C site.new --strip-components=1
    test -s site.new/index.html
    mkdir -p site
    find site -mindepth 1 -delete
    cp -a site.new/. site/
    rm -rf site.new /tmp/homesaldo-site.tgz'; then
    echo "$sha" > "$STATE/site"
    log "Website ${sha:0:7}"
  else
    log "could not put website ${sha:0:7} in place; trying again next time"
  fi
  rm -rf "$tmp"/homesaldo-*
fi

# 3. Every night at 03:00, or now with --images: updates for the container and its images.
DOWNLOAD=$(cat <<'EOF'
fail=""
if command -v apt-get >/dev/null; then
  { apt-get -qq update && apt-get -qq -y -d --with-new-pkgs upgrade >/dev/null; } || fail="$fail apt"
fi
docker pull -q ghcr.io/home-assistant/home-assistant:stable >/dev/null || fail="$fail home-assistant"
docker tag nginx:alpine nginx:homesaldo-previous 2>/dev/null || true
docker pull -q nginx:alpine >/dev/null || fail="$fail nginx"
echo "$fail"
EOF
)
INSTALL=$(cat <<'EOF'
command -v apt-get >/dev/null || exit 0
export DEBIAN_FRONTEND=noninteractive
apt-get -qq -y --no-download --with-new-pkgs \
  -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold upgrade >/dev/null
EOF
)
# Keep the Home Assistant images that are named here, and stable; remove the others.
CLEANUP=$(cat <<'EOF'
for t in $(docker images --format '{{.Tag}}' ghcr.io/home-assistant/home-assistant); do
  case " stable $* " in
    *" $t "*) ;;
    *) docker rmi "ghcr.io/home-assistant/home-assistant:$t" >/dev/null 2>&1 || true ;;
  esac
done
docker image prune -f >/dev/null 2>&1 || true
EOF
)
if [ "${1:-}" = "--images" ] || { [ "$(date +%H)" = 03 ] && [ "$(cat "$STATE/images" 2>/dev/null)" != "$(date +%F)" ]; }; then
  date +%F > "$STATE/images"
  free=$(ct 'docker image prune -f >/dev/null 2>&1; df -Pk /var/lib/docker | awk "NR==2 {print \$4}"' || echo 0)
  if [ "${free:-0}" -lt 3000000 ]; then
    alert "less than 3 GB free in container $CT, so no updates tonight"
  elif ! pvesh set "$FW" --policy_out ACCEPT; then
    alert "could not open the firewall of container $CT for the updates"
  else
    # The door is open: only download, at most 5 minutes, then close it again.
    for _ in $(seq 30); do
      pct exec "$CT" -- getent hosts ghcr.io >/dev/null 2>&1 && break
      sleep 1
    done
    failed=$(pct exec "$CT" -- timeout 300 sh -c "$DOWNLOAD") || failed=" (not done within 5 minutes)"
    close_fw || true
    [ -z "${failed// /}" ] || alert "downloading the updates failed:$failed; the rest goes on, and tomorrow it tries again"

    # The container itself, from what was downloaded (and only when that all came in).
    case "$failed" in
      *apt*|*minutes*) ;;
      *) ct "$INSTALL" || alert "installing the updates of container $CT failed" ;;
    esac
    ct 'docker ps -q >/dev/null' || alert "Docker does not answer after the updates of container $CT"

    # Home Assistant: a newer stable, unless that is the version that had to be undone.
    new=$(pct exec "$CT" -- docker image inspect -f '{{index .Config.Labels "io.hass.version"}}' "$HA:stable" 2>/dev/null || true)
    cur=$(pct exec "$CT" -- docker inspect -f '{{index .Config.Labels "io.hass.version"}}' homesaldo-demo 2>/dev/null || true)
    if [ -n "$new" ] && [ -n "$cur" ] && newer "$new" "$cur" && [ "$new" != "$(cat "$STATE/bad-ha" 2>/dev/null)" ]; then
      # Name both versions, so the way back stays there.
      rc=0
      if ct "docker tag \$(docker inspect -f '{{.Image}}' homesaldo-demo) $HA:$cur && docker tag $HA:stable $HA:$new"; then
        change_ha "Home Assistant $cur -> $new in the demo" \
          "sed -i -E 's|($HA):[^[:space:]]+|\\1:$new|' docker-compose.yml" \
          "sed -i -E 's|($HA):[^[:space:]]+|\\1:$cur|' docker-compose.yml" || rc=$?
      else
        rc=2
      fi
      case $rc in
        0) rm -f "$STATE/bad-ha"; echo "$cur" > "$STATE/ha-previous" ;;
        1) echo "$new" > "$STATE/bad-ha" ;;
        *) alert "Home Assistant $new is ready, but switching to it did not start: tried again tomorrow" ;;
      esac
    fi

    # nginx: a newer image must still serve the website, or the previous one comes back.
    ct 'cd /opt/homesaldo && docker compose up -d >/dev/null 2>&1' || true
    web_ok=""
    for _ in $(seq 10); do
      if pct exec "$CT" -- docker exec homesaldo-website wget -q -O /dev/null http://127.0.0.1/ >/dev/null 2>&1; then web_ok=1; break; fi
      sleep 3
    done
    if [ -z "$web_ok" ]; then
      if ct 'docker image inspect nginx:homesaldo-previous >/dev/null 2>&1 && docker tag nginx:homesaldo-previous nginx:alpine &&
             cd /opt/homesaldo && docker compose up -d website >/dev/null 2>&1'; then
        alert "the new nginx did not serve the website, so the previous one is back"
      else
        alert "the website does not answer: look at it yourself"
      fi
    fi

    running=$(pct exec "$CT" -- docker inspect -f '{{index .Config.Labels "io.hass.version"}}' homesaldo-demo 2>/dev/null || true)
    pct exec "$CT" -- sh -c "$CLEANUP" sh "$running" "$(cat "$STATE/ha-previous" 2>/dev/null)" || true
  fi
fi
