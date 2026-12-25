#!/usr/bin/env bash
# VM1 (bsai25026-web): Nginx serving the Vue build and forwarding /api/ to VM2.
#
#   git clone https://github.com/Wassay-Amir/Personal-Subscription-Management-System.git
#   cd Personal-Subscription-Management-System
#   sudo bash deploy/vm1-web/setup.sh ~/dist      # ~/dist = the frontend build copied from the laptop with scp
#
# Safe to run again: to publish a new frontend build, copy it over and run this again.
set -euo pipefail

API_HOST=api.lab.local
API_IP=192.168.26.20
LAB_IP=192.168.26.10
WEB_ROOT=/var/www/app

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

step() { echo; echo "==> $*"; }
fail() { echo "ERROR: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || fail "run with sudo: sudo bash deploy/vm1-web/setup.sh ~/dist"
USER_HOME="$(getent passwd "${SUDO_USER:-root}" | cut -d: -f6)"
DIST="${1:-$USER_HOME/dist}"
[ -f "$DIST/index.html" ] || fail "no frontend build at '$DIST'. On the laptop run 'npm run build' in frontend/ and scp the dist folder here (see DEPLOY.md)."
ip -4 addr show | grep -q "inet $LAB_IP/" || echo "WARNING: $LAB_IP is not configured yet. Apply deploy/netplan/vm1-web.yaml first (see DEPLOY.md)."

step "Installing Nginx"
apt-get update -q
DEBIAN_FRONTEND=noninteractive apt-get install -y -q nginx curl

step "Mapping $API_HOST to VM2 ($API_IP) in /etc/hosts"
sed -i "/[[:space:]]$API_HOST\$/d" /etc/hosts
echo "$API_IP $API_HOST" >> /etc/hosts
grep "$API_HOST" /etc/hosts

step "Publishing the frontend from $DIST to $WEB_ROOT"
rm -rf "$WEB_ROOT"
mkdir -p "$WEB_ROOT"
cp -r "$DIST/." "$WEB_ROOT/"
chown -R root:root "$WEB_ROOT"
chmod -R a+rX "$WEB_ROOT"

if [ -e /etc/nginx/sites-enabled/subscription-app ]; then
  step "HTTPS is already set up (deploy/vm1-web/secure.sh): frontend updated, Nginx site unchanged"
  exit 0
fi

step "Enabling the Nginx site 'lab' (and disabling the default site)"
install -m 644 "$HERE/lab.nginx" /etc/nginx/sites-available/lab
ln -sf /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl enable nginx
systemctl restart nginx

step "Checking the app through Nginx"
curl -fsS -o /dev/null "http://127.0.0.1/" && echo "frontend: OK"
if curl -fsS "http://127.0.0.1/api/v1/health"; then
  echo
  echo
  echo "VM1 is ready. Open http://$LAB_IP in the laptop's browser."
else
  echo
  echo "The frontend is up, but /api/ did not answer. Is VM2 running? Try: ping $API_HOST"
  echo "and on VM2: sudo systemctl status subscription-api"
fi
