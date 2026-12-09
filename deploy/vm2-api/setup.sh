#!/usr/bin/env bash
# VM2 (bsai25026-api): PostgreSQL 16 + the FastAPI backend under systemd.
#
#   git clone https://github.com/Wassay-Amir/Personal-Subscription-Management-System.git
#   cd Personal-Subscription-Management-System
#   sudo bash deploy/vm2-api/setup.sh
#
# Safe to run again (for example after a git pull): it keeps the existing .env,
# database and data, copies the new code and restarts the service.
set -euo pipefail

APP_DIR=/opt/subscription-app
APP_USER=subapp
DB_NAME=subscription_db
DB_USER=subapp
LAB_IP=192.168.26.20
SERVICE=subscription-api

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
HERE="$REPO_DIR/deploy/vm2-api"
ENV_FILE="$APP_DIR/.env"

step() { echo; echo "==> $*"; }
fail() { echo "ERROR: $*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || fail "run with sudo: sudo bash deploy/vm2-api/setup.sh"
. /etc/os-release
[ "${VERSION_ID:-}" = "24.04" ] || echo "WARNING: written for Ubuntu Server 24.04 (PostgreSQL 16, Python 3.12); this is ${PRETTY_NAME:-unknown}."
ip -4 addr show | grep -q "inet $LAB_IP/" || echo "WARNING: $LAB_IP is not configured yet. Apply deploy/netplan/vm2-api.yaml first (see DEPLOY.md)."

step "Installing packages (PostgreSQL, Python venv, rsync)"
apt-get update -q
DEBIAN_FRONTEND=noninteractive apt-get install -y -q postgresql python3-venv rsync curl
PG_VER="$(ls /etc/postgresql | sort -V | tail -n 1)"
PG_CONF="/etc/postgresql/$PG_VER/main"

step "Configuring PostgreSQL $PG_VER: localhost only, app user only from 127.0.0.1/32 (scram-sha-256)"
install -m 644 -o postgres -g postgres "$HERE/postgresql-lab.conf" "$PG_CONF/conf.d/lab.conf"
[ -f "$PG_CONF/pg_hba.conf.orig" ] || cp -p "$PG_CONF/pg_hba.conf" "$PG_CONF/pg_hba.conf.orig"
sed -e "s/__DB_NAME__/$DB_NAME/" -e "s/__DB_USER__/$DB_USER/" "$HERE/pg_hba.conf" > "$PG_CONF/pg_hba.conf"
chown postgres:postgres "$PG_CONF/pg_hba.conf"
chmod 640 "$PG_CONF/pg_hba.conf"
systemctl enable postgresql
systemctl restart postgresql

step "Creating the system user '$APP_USER' and copying the code to $APP_DIR"
id -u "$APP_USER" >/dev/null 2>&1 || useradd --system --home-dir "$APP_DIR" --shell /usr/sbin/nologin "$APP_USER"
mkdir -p "$APP_DIR"
rsync -a --delete \
  --exclude .git --exclude venv --exclude .env --exclude frontend --exclude docs --exclude __pycache__ \
  "$REPO_DIR/" "$APP_DIR/"

step "Installing Python packages into $APP_DIR/venv"
[ -x "$APP_DIR/venv/bin/python" ] || python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install -q --upgrade pip
"$APP_DIR/venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"

if [ -f "$ENV_FILE" ]; then
  step "Keeping the existing $ENV_FILE (secrets, database password)"
else
  step "Creating database '$DB_NAME', user '$DB_USER' and $ENV_FILE with fresh secrets"
  DB_PASS="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')"
  sudo -u postgres psql -q -v ON_ERROR_STOP=1 \
    -v db_user="$DB_USER" -v db_pass="$DB_PASS" -v db_name="$DB_NAME" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN', :'db_user')
  WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'db_user') \gexec
ALTER ROLE :"db_user" WITH LOGIN PASSWORD :'db_pass';
SELECT format('CREATE DATABASE %I OWNER %I', :'db_name', :'db_user')
  WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'db_name') \gexec
SQL
  JWT_SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
  FERNET_KEY="$("$APP_DIR/venv/bin/python" -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')"
  umask 077
  cat > "$ENV_FILE" <<EOF
# Created by deploy/vm2-api/setup.sh. Never commit this file.
DATABASE_URL=postgresql+psycopg2://$DB_USER:$DB_PASS@127.0.0.1:5432/$DB_NAME
JWT_SECRET=$JWT_SECRET
FERNET_KEY=$FERNET_KEY
JWT_EXPIRE_MINUTES=30
SERVER_IP=$LAB_IP
COOKIE_SECURE=false
EOF
  umask 022
fi
chown -R "$APP_USER:$APP_USER" "$APP_DIR"
chmod 600 "$ENV_FILE"

step "Installing and starting the systemd service '$SERVICE'"
install -m 644 "$HERE/$SERVICE.service" "/etc/systemd/system/$SERVICE.service"
systemctl daemon-reload
systemctl enable "$SERVICE"
systemctl restart "$SERVICE"

step "Checking http://$LAB_IP:8000/api/v1/health"
for _ in $(seq 1 15); do
  if curl -fsS "http://$LAB_IP:8000/api/v1/health"; then
    echo
    echo
    echo "VM2 is ready. Make an admin account with:"
    echo "  cd $APP_DIR && sudo -u $APP_USER venv/bin/python -m scripts.create_admin admin@example.com"
    exit 0
  fi
  sleep 1
done
echo
systemctl --no-pager status "$SERVICE" || true
fail "the backend did not answer. See: sudo journalctl -u $SERVICE -n 50"
