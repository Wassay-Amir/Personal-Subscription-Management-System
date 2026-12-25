# Phase 2 deployment: two VMs

The browser only ever talks to **VM1**. Nginx on VM1 serves the Vue build and forwards every `/api/` request to **VM2**, where FastAPI (gunicorn) and PostgreSQL run.

```
Laptop 192.168.26.1 --HTTP:80--> VM1 bsai25026-web 192.168.26.10 (Nginx + /var/www/app)
                                   |  /api/  ->  api.lab.local:8000
                                   v
                                 VM2 bsai25026-api 192.168.26.20 (gunicorn :8000, PostgreSQL 127.0.0.1:5432)
```

| Hostname | Lab IP / mask | Gateway | Role |
|---|---|---|---|
| `bsai25026-web` | 192.168.26.10/24 | none (on-link) | VM1: Nginx + frontend |
| `bsai25026-api` | 192.168.26.20/24 | none (on-link) | VM2: backend + PostgreSQL |

`26` comes from the lower roll number (BSAI25026). Everything below assumes **Ubuntu Server 24.04** (it ships PostgreSQL 16 and Python 3.12) and **VirtualBox**.

Files used: `deploy/netplan/`, `deploy/vm1-web/`, `deploy/vm2-api/`.

---

## 1. Host-only network (on the laptop, once)

VirtualBox → **File → Tools → Network Manager → Host-only Networks → Create**:
- IPv4 address `192.168.26.1`, mask `255.255.255.0`
- **DHCP Server: off** (untick "Enable Server")

## 2. Create the two VMs

For each VM: Ubuntu Server 24.04, 1-2 GB RAM, 10 GB disk, **no desktop**.
- **Adapter 1: NAT** (internet, only for `apt install` and `git clone`)
- **Adapter 2: Host-only**, the network from step 1
- During the Ubuntu install, tick **Install OpenSSH server**. Server names: `bsai25026-web` and `bsai25026-api`.

If you named them differently, set the hostname now (VM1 shown; use `bsai25026-api` on VM2):
```bash
sudo hostnamectl set-hostname bsai25026-web
sudo sed -i 's/^127\.0\.1\.1.*/127.0.1.1 bsai25026-web/' /etc/hosts
```
Log out and back in so the prompt shows the hostname (needed in every screenshot).

## 3. Static lab IPs with netplan (both VMs)

```bash
git clone https://github.com/Wassay-Amir/Personal-Subscription-Management-System.git
cd Personal-Subscription-Management-System
ip link                     # find the two adapter names, e.g. enp0s3 (NAT) and enp0s8 (host-only)
```
If your names are not `enp0s3` / `enp0s8`, edit them in the YAML file first. Then:

VM1:
```bash
sudo cp deploy/netplan/vm1-web.yaml /etc/netplan/60-lab.yaml
```
VM2:
```bash
sudo cp deploy/netplan/vm2-api.yaml /etc/netplan/60-lab.yaml
```
Both:
```bash
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
ip addr show            # host-only adapter has 192.168.26.10 or .20
ip route                # the only default route is via the NAT adapter; 192.168.26.0/24 is on-link
```
Check: from VM1 `ping -c 3 192.168.26.20`, from VM2 `ping -c 3 192.168.26.10`, from the laptop `ping 192.168.26.10`.

## 4. VM2: backend + database

```bash
cd ~/Personal-Subscription-Management-System
sudo bash deploy/vm2-api/setup.sh
```
This installs PostgreSQL 16 and Python, makes PostgreSQL listen on `localhost` only, allows the app user only from `127.0.0.1/32` with `scram-sha-256`, creates the database with a random password, writes `/opt/subscription-app/.env` with fresh secrets (`SERVER_IP=192.168.26.20`), and starts the `subscription-api` systemd service (gunicorn on `192.168.26.20:8000`). It ends by printing `/api/v1/health`.

Optional admin account:
```bash
cd /opt/subscription-app && sudo -u subapp venv/bin/python -m scripts.create_admin admin@example.com
```

## 5. Laptop: build the frontend and copy it to VM1

PowerShell, in the project folder (`<user>` = your Ubuntu user on VM1):
```powershell
cd frontend
npm install
npm run build
scp -r dist <user>@192.168.26.10:~/
```

## 6. VM1: Nginx

```bash
cd ~/Personal-Subscription-Management-System
sudo bash deploy/vm1-web/setup.sh ~/dist
```
This installs Nginx, adds `192.168.26.20 api.lab.local` to `/etc/hosts`, copies the build to `/var/www/app`, enables the `lab` site (`deploy/vm1-web/lab.nginx`, the exact config from the handout) and checks the API through the proxy.

## 7. Try it

Open **http://192.168.26.10** on the laptop: register, log in, add a subscription, see the list. The **Status** page shows that VM2 answered and that your laptop's IP arrived in `X-Real-IP`.

## 8. Reboot test

```bash
sudo reboot          # on both VMs
```
After they are back, http://192.168.26.10 works again with no manual steps (PostgreSQL, `subscription-api` and Nginx are all enabled services).

## Updating later

- Backend changed: on VM2 `git pull` in the repo, then `sudo bash deploy/vm2-api/setup.sh` again (keeps `.env` and data).
- Frontend changed: build and `scp` again (step 5), then `sudo bash deploy/vm1-web/setup.sh ~/dist` on VM1.

---

## Evidence commands (Phase 2 report)

Run each in a terminal whose prompt shows the hostname.

| Evidence | Where | Command |
|---|---|---|
| Addressing (MACs) | both | `ip link` |
| Default route | both | `ip route` |
| Connectivity | both | `ip addr`, `ip route`, `ip neigh`, `ping -c 3 192.168.26.20` (VM1) / `ping -c 3 192.168.26.10` (VM2) |
| Name resolution | VM1 | `cat /etc/hosts` and `ping -c 3 api.lab.local` |
| Services | both | `sudo ss -tulnp` (VM2: `192.168.26.20:8000` and `127.0.0.1:5432`; VM1: `0.0.0.0:80`) |
| Integration | laptop | browser on `http://192.168.26.10` (login, form, list) and `curl http://192.168.26.10/api/v1/health` (VM2's hostname, `"database": true`) |
| Client IP through proxy | laptop + VM2 | `curl http://192.168.26.10/api/v1/whoami`, then on VM2 `sudo journalctl -u subscription-api -n 20`: the access log shows `192.168.26.10` as the client and the app log line shows `X-Real-IP=192.168.26.1` |
| Reboot | both | `sudo reboot`, then `systemctl status subscription-api postgresql` (VM2) / `systemctl status nginx` (VM1) |

## Troubleshooting

| Problem | Check |
|---|---|
| VMs can't ping each other | adapter 2 is Host-only on the same network; adapter names in `/etc/netplan/60-lab.yaml` match `ip link`; `sudo netplan apply` |
| Laptop can't ping the VMs | the host-only adapter on Windows has `192.168.26.1` |
| `502 Bad Gateway` in the browser | VM2 backend is down: `sudo systemctl status subscription-api`, `sudo journalctl -u subscription-api -n 50` |
| `subscription-api` keeps restarting | `192.168.26.20` not configured on VM2 (`ip addr`), or see the journal |
| Login works but you are logged out at once | `COOKIE_SECURE` must be `false` in `/opt/subscription-app/.env` on plain HTTP, and `true` with HTTPS (Phase 3) |
| Page refresh on `/status` gives 404 | the `lab` site is not enabled: `ls /etc/nginx/sites-enabled/` should show only `lab` |

---

# Phase 3: securing the two VMs

Run these after the Phase 2 steps above, in the project folder on each VM.

VM2 (Secure cookie, and gunicorn trusts forwarded headers only from VM1):
```bash
sudo bash deploy/vm2-api/secure.sh
```
VM1 (self-signed certificate, TLS 1.2/1.3, port 80 redirects to HTTPS, 5 logins per minute with 429):
```bash
sudo bash deploy/vm1-web/secure.sh
```
Firewall, from the VM console:
```bash
sudo bash deploy/firewall/ufw_vm1.sh     # on VM1
sudo bash deploy/firewall/ufw_vm2.sh     # on VM2
```
Open **https://192.168.26.10** (the browser warns because the certificate is self-signed). From now on the backend is only reachable through VM1, and `/whoami` shows the laptop's address as `client_ip`, because the backend trusts the header that VM1 sends.

If VirtualBox runs on top of Hyper-V (Windows with WSL), give each VM **one** CPU: with two, Ubuntu can stop at "Loading essential drivers".

---

# Phase 3: Docker deployment (third VM)

`bsai25026-docker`, `192.168.26.30/24`: Ubuntu Server 24.04 with a NAT adapter and the same host-only adapter as the other VMs. **Do not enable UFW here**, because ports published by Docker bypass it.

```bash
git clone https://github.com/Wassay-Amir/Personal-Subscription-Management-System.git
cd Personal-Subscription-Management-System
sudo cp deploy/netplan/vm3-docker.yaml /etc/netplan/60-lab.yaml
sudo chmod 600 /etc/netplan/60-lab.yaml && sudo netplan apply
sudo bash deploy/docker/setup.sh
```
The script installs Docker Engine, creates `.env` (random secrets) and a self-signed certificate, then builds and starts three containers on the network `lab-net`. Open **https://192.168.26.30**.

| Container | Image | Port | Reachable from |
|---|---|---|---|
| `web` | `nginx:stable` + Vue build | 443, published | anywhere on the lab network |
| `api` | `python:3.12-slim` + backend | 8000, not published | containers on `lab-net`, by name (`http://api:8000`) |
| `db` | `postgres:16`, volume `db-data` | 5432, not published | containers on `lab-net`, by name (`db:5432`) |

After a `git pull`, run the setup script again. The data, `.env` and certificate are kept.
