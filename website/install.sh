#!/usr/bin/env bash
# Installs Docker, puts the website and the demo in /opt/homesaldo and starts both.
# Run as root inside the new LXC, from the unpacked folder: bash install.sh
set -euo pipefail
cd "$(dirname "$0")"

apt-get update
apt-get install -y ca-certificates curl cron
command -v docker > /dev/null || curl -fsSL https://get.docker.com | sh

mkdir -p /opt/homesaldo
cp -r site demo docker-compose.yml reset-demo.sh save-clean-demo.sh update-homesaldo.sh set-demo-user.sh /opt/homesaldo/
chmod +x /opt/homesaldo/*.sh

/opt/homesaldo/update-homesaldo.sh --no-restart

cd /opt/homesaldo
docker compose up -d

# Every night at 04:00 the demo starts fresh from the saved clean copy.
echo "0 4 * * * root /opt/homesaldo/reset-demo.sh >> /var/log/homesaldo-reset.log 2>&1" > /etc/cron.d/homesaldo-demo

echo
echo "Done. Website: http://$(hostname -I | awk '{print $1}'):8080  Demo: http://$(hostname -I | awk '{print $1}'):8123"
