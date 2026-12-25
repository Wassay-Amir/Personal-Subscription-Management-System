#!/usr/bin/env bash
# Creates .env (random secrets) and the self-signed certificate for the Docker VM.
# Existing files are kept, so it is safe to run again.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."

HOST_NAME=bsai25026-docker
LAB_IP=192.168.26.30
CERTS=deploy/docker/certs

if [ -f .env ]; then
  grep -q '^DB_PASSWORD=' .env || { echo "ERROR: .env exists but is not a Docker .env (no DB_PASSWORD). Move it away first." >&2; exit 1; }
  echo "Keeping the existing .env"
else
  (umask 077; cat > .env <<ENV
# Created by deploy/docker/make_secrets.sh for docker-compose.yml. Never commit this file.
DB_NAME=subscription_db
DB_USER=subapp
DB_PASSWORD=$(openssl rand -hex 24)
JWT_SECRET=$(openssl rand -hex 48)
FERNET_KEY=$(openssl rand -base64 32 | tr '+/' '-_')
JWT_EXPIRE_MINUTES=30
SERVER_IP=$LAB_IP
COOKIE_SECURE=true
ENV
  )
  echo "Created .env with fresh secrets"
fi

if [ -f "$CERTS/web.crt" ] && [ -f "$CERTS/web.key" ]; then
  echo "Keeping the existing certificate"
else
  mkdir -p "$CERTS"
  openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
    -keyout "$CERTS/web.key" -out "$CERTS/web.crt" \
    -subj "/CN=$HOST_NAME" -addext "subjectAltName=DNS:$HOST_NAME,IP:$LAB_IP" 2>/dev/null
  chmod 600 "$CERTS/web.key"
  echo "Created the certificate for $HOST_NAME and $LAB_IP"
fi
