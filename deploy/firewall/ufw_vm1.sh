#!/usr/bin/env bash
# VM1 (bsai25026-web) firewall. Run in the VM console: sudo bash deploy/firewall/ufw_vm1.sh
set -euo pipefail
ufw default deny incoming
ufw default allow outgoing
ufw allow from 192.168.26.1 to any port 22 proto tcp   # SSH from the laptop only; before enabling
ufw allow 80/tcp                                       # only answers with a redirect to HTTPS
ufw allow 443/tcp
ufw --force enable
ufw status verbose
ufw status numbered
