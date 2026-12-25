#!/usr/bin/env bash
# VM2 (bsai25026-api) firewall. Run in the VM console: sudo bash deploy/firewall/ufw_vm2.sh
# There is no rule for 5432 on purpose: PostgreSQL is only used inside this VM.
set -euo pipefail
ufw default deny incoming
ufw default allow outgoing
ufw allow from 192.168.26.1 to any port 22 proto tcp     # SSH from the laptop only; before enabling
ufw allow from 192.168.26.10 to any port 8000 proto tcp  # API from VM1 only
ufw --force enable
ufw status verbose
ufw status numbered
