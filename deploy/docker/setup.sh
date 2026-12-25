#!/usr/bin/env bash
# Docker VM (bsai25026-docker, 192.168.26.30): installs Docker Engine + Compose and starts the app.
#   sudo bash deploy/docker/setup.sh
# Safe to run again (for example after git pull): it rebuilds the images and keeps .env, certificate and data.
# UFW stays off here: ports published by Docker bypass UFW.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
[ "$(id -u)" -eq 0 ] || { echo "ERROR: run with sudo" >&2; exit 1; }
OWNER="${SUDO_USER:-root}"

if ! docker compose version >/dev/null 2>&1; then
  echo "==> Installing Docker Engine from Docker's apt repository"
  apt-get update -q
  apt-get install -y -q ca-certificates curl openssl
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
  . /etc/os-release
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $VERSION_CODENAME stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -q
  apt-get install -y -q docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
[ "$OWNER" = root ] || usermod -aG docker "$OWNER"

echo "==> Secrets and certificate"
sudo -u "$OWNER" bash deploy/docker/make_secrets.sh

echo "==> Building and starting web, api and db"
docker compose up -d --build --wait
docker compose ps
curl -ksS https://localhost/api/v1/health; echo
echo "Ready: https://192.168.26.30   (log out and in once to use docker without sudo)"
echo "Admin account: docker compose exec api python -m scripts.create_admin admin@example.com"
