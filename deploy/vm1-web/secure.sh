#!/usr/bin/env bash
# VM1 (bsai25026-web), Phase 3: HTTPS, redirect from port 80, login rate limit.
#   sudo bash deploy/vm1-web/secure.sh        (after deploy/vm1-web/setup.sh)
# Safe to run again: an existing certificate is kept.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
[ "$(id -u)" -eq 0 ] || { echo "ERROR: run with sudo" >&2; exit 1; }

HOST_NAME=bsai25026-web
LAB_IP=192.168.26.10
CRT=/etc/ssl/certs/web.crt
KEY=/etc/ssl/private/web.key

if [ -f "$CRT" ] && [ -f "$KEY" ]; then
  echo "==> Keeping the existing certificate"
else
  echo "==> Creating a self-signed certificate for $HOST_NAME and $LAB_IP"
  openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
    -keyout "$KEY" -out "$CRT" \
    -subj "/CN=$HOST_NAME" -addext "subjectAltName=DNS:$HOST_NAME,IP:$LAB_IP" 2>/dev/null
  chmod 600 "$KEY"
fi
openssl x509 -in "$CRT" -noout -subject -dates -ext subjectAltName

echo "==> Enabling the HTTPS site (replaces the plain HTTP site 'lab')"
install -m 644 deploy/nginx/subscription-app.conf /etc/nginx/sites-available/subscription-app
ln -sf /etc/nginx/sites-available/subscription-app /etc/nginx/sites-enabled/subscription-app
rm -f /etc/nginx/sites-enabled/lab /etc/nginx/sites-enabled/default
nginx -t
systemctl reload nginx
echo "Ready: https://$LAB_IP"
