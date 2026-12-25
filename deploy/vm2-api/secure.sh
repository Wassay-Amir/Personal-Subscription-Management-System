#!/usr/bin/env bash
# VM2 (bsai25026-api), Phase 3: Secure cookie, and trust forwarded headers only from VM1.
#   sudo bash deploy/vm2-api/secure.sh        (after deploy/vm2-api/setup.sh)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
[ "$(id -u)" -eq 0 ] || { echo "ERROR: run with sudo" >&2; exit 1; }

echo "==> COOKIE_SECURE=true"
sed -i 's/^COOKIE_SECURE=.*/COOKIE_SECURE=true/' /opt/subscription-app/.env
grep '^COOKIE_SECURE=' /opt/subscription-app/.env

echo "==> Service with --forwarded-allow-ips=192.168.26.10"
install -m 644 deploy/vm2-api/subscription-api.service /etc/systemd/system/subscription-api.service
systemctl daemon-reload
systemctl restart subscription-api
sleep 5
systemctl is-active subscription-api
