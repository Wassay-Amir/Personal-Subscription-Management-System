# Personal Subscription Management and Renewal Tracking System

A secure full-stack web application that helps users manage their subscriptions in one place. Users can add, view, update and delete subscriptions, track prices and billing cycles, and monitor upcoming renewal dates.

## Main Features
- User registration, login, logout and change password
- Secure authentication with a JWT in an HttpOnly cookie
- Add, view, update and delete subscriptions
- Track prices, billing cycles and renewal dates
- Active, cancelled and expired subscriptions
- User and admin roles
- Phone number encrypted at rest (Fernet)

## Technology Stack
- **Backend:** Python 3.12, FastAPI
- **Database:** PostgreSQL 16, SQLAlchemy ORM, psycopg2-binary
- **Authentication:** PyJWT (HS256) and bcrypt
- **Encryption:** Fernet (cryptography)
- **Frontend:** Vue 3 and Vite
- **Networking:** Python socket programming

## Team
- Team Member 1: AbdulWassay Amir
- Team Member 2: Shahzaib Khan

## Project Phases
1. Backend, Database and Sockets
2. Frontend, Integration and VM Deployment
3. Network Security, Docker and Submission

---

## Quick start (backend)

You need Python 3.12 and PostgreSQL 16 running. All commands run from the project root.

**1. Create a virtual environment and install the packages**

Windows (PowerShell):
```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Linux / WSL:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**2. Create your `.env` (fresh secrets) and the database**
```
python -m scripts.make_env
```
It asks for your PostgreSQL user, password, host and port (Enter keeps the default), writes `.env`, and creates the `subscription_db` database if it does not exist. Every machine gets its own secrets; `.env` is never committed.

**3. Start the API**
```
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
Tables are created automatically on start. Open http://127.0.0.1:8000/api/docs to try every route, or check http://127.0.0.1:8000/api/v1/health.

**4. (Optional) Make an admin account**
```
python -m scripts.create_admin admin@example.com
```

That's it: after a `git pull` you only repeat step 1's `pip install -r requirements.txt` when `requirements.txt` changed.

## Quick start (frontend)

You need Node.js 20.19 or newer (LTS) and the backend running on port 8000 (see above). In a second terminal:
```
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Vite forwards every `/api` request to the backend at `127.0.0.1:8000`, so there is nothing to configure.

For the VM, build the static files with `npm run build`; they end up in `frontend/dist/`.

## Deployment

The app is deployed in two ways. Every step is in **[DEPLOY.md](DEPLOY.md)**.

| | Two VMs | Docker (third VM) |
|---|---|---|
| Address | https://192.168.26.10 | https://192.168.26.30 |
| Frontend | Nginx on VM1 `bsai25026-web` (`.10`) | container `web` |
| Backend | gunicorn under systemd on VM2 `bsai25026-api` (`.20`) | container `api` |
| Database | PostgreSQL 16 on VM2, `127.0.0.1` only | container `db`, volume `db-data` |
| Reachable from outside | 443, 80 (redirect), SSH from the laptop only | 443 only |

Security in both: self-signed certificate with TLS 1.2/1.3, `Secure` + `HttpOnly` + `SameSite=Strict` login cookie, and a login rate limit in Nginx (5 per minute per client, then `429`). The two VMs are also protected by UFW. The browser warns about the certificate because it is self-signed.

### Settings (`.env`)
| Key | Meaning |
|---|---|
| `DATABASE_URL` | `postgresql+psycopg2://user:password@127.0.0.1:5432/subscription_db` |
| `JWT_SECRET` | Signs the login token. Random, per machine. |
| `FERNET_KEY` | Encrypts phone numbers. Changing it makes stored phones unreadable. |
| `JWT_EXPIRE_MINUTES` | Login lifetime, 15 to 30 (default 30). |
| `SERVER_IP` | IP shown by `/health` and `/whoami`. Laptop `127.0.0.1`, VM2 `192.168.26.20`, Docker `192.168.26.30`. |
| `COOKIE_SECURE` | `false` on plain HTTP (Phases 1-2), `true` with HTTPS (Phase 3). |

The Docker VM has its own `.env`, created by `deploy/docker/make_secrets.sh` (`DB_NAME`, `DB_USER` and `DB_PASSWORD` instead of `DATABASE_URL`).

See `.env.example` for the template. The app refuses to start, with a clear message, if a required value is missing.

---

## Project structure
```
backend/
  main.py          app, error handlers (422 -> 400), routers under /api/v1
  config.py        reads .env
  database.py      engine, session, table creation
  security.py      bcrypt, JWT, Fernet
  deps.py          current_user (401) and require_admin (403)
  responses.py     {"success", "message", "data"} helpers
  models/          User, Record (SQLAlchemy)
  schemas/         request validation (Pydantic)
  routes/          auth.py, records.py, admin.py, system.py
scripts/
  make_env.py      create .env + database
  create_admin.py  create or promote an admin
  show_db.py       print stored hashes and encrypted phones (evidence)
frontend/
  vite.config.js   dev server on 5173, proxies /api to the backend
  src/api.js       fetch helper (relative URLs, sends the cookie)
  src/auth.js      current user from /auth/me, login, logout, register
  src/router.js    pages and the logged-in / logged-out guard
  src/subscriptions.js   subscription API calls, monthly cost and renewal-date helpers
  src/views/       Subscriptions (list + totals), Subscription form (add/edit),
                   Users (admin only), Status, Login, Register, Change password
deploy/
  netplan/         static lab IPs for the three VMs
  vm1-web/         setup.sh (Nginx, HTTP), secure.sh (certificate, HTTPS)
  vm2-api/         setup.sh (PostgreSQL, systemd service), secure.sh (Secure cookie)
  nginx/           HTTPS site for VM1: TLS, redirect, login rate limit
  firewall/        UFW script and status for VM1 and VM2
  docker/          setup.sh, secrets and certificate script, Nginx config, web image
Dockerfile         backend image
docker-compose.yml web, api and db on the network lab-net
DEPLOY.md          step-by-step deployment and evidence commands
server.py, client.py   Phase 1 socket programs (port 9000)
docs/              evidence reports
```

---

## API reference (for the frontend)

Base path `/api/v1`. Always call it with **relative URLs** (`/api/v1/...`) and send the cookie:
```js
const res = await fetch('/api/v1/records', { credentials: 'include' })
const body = await res.json()   // { success, message, data }
```
Every response has the same shape:
```json
{ "success": true, "message": "OK", "data": ... }
{ "success": false, "message": "Invalid input", "data": ["price: Input should be greater than or equal to 0"] }
```
The login token is an **HttpOnly cookie** named `token`. JavaScript cannot read it and must not store anything in localStorage. Use `GET /auth/me` to find out who is logged in.

| Method | Path | Auth | Body | Success | Errors |
|---|---|---|---|---|---|
| POST | `/auth/register` | - | `{email, password}` (8+ chars) | 201 `{id, email, role}` | 400 |
| POST | `/auth/login` | - | `{email, password}` | 200 `{id, email, role}` + cookie | 400, 401 |
| POST | `/auth/logout` | - | - | 200, cookie removed | - |
| GET | `/auth/me` | user | - | 200 `{id, email, role}` | 401 |
| POST | `/auth/change-password` | user | `{old_password, new_password}` | 200 | 400, 401 |
| GET | `/records` | user | - | 200 list of records | 401 |
| POST | `/records` | user | record | 201 record | 400, 401 |
| GET | `/records/{id}` | user | - | 200 record | 401, 404 |
| PUT | `/records/{id}` | user | record | 200 record | 400, 401, 404 |
| DELETE | `/records/{id}` | user | - | 200 | 401, 404 |
| GET | `/admin/users` | admin | - | 200 list of users | 401, 403 |
| GET | `/health` | - | - | 200 `{hostname, ip, database}` | - |
| GET | `/whoami` | - | - | 200 `{client_ip, server_ip, type, x_real_ip, x_forwarded_for}` | - |

A **record** (subscription):
```json
{
  "name": "Netflix",
  "price": 9.99,
  "billing_cycle": "monthly",
  "renewal_date": "2026-12-30",
  "status": "active",
  "phone": "+923001234567"
}
```
- `billing_cycle`: `weekly`, `monthly` or `yearly`
- `status`: `active`, `cancelled` or `expired` (default `active`)
- `price`: 0 or more, at most 2 decimals
- `renewal_date`: a real date, `YYYY-MM-DD`
- `phone`: 7 to 15 digits, optional leading `+`
- Responses add `id`. Lists are sorted by renewal date.

Status codes: 200 OK, 201 created, 400 bad input, 401 not logged in / session expired, 403 not allowed (not admin), 404 not found (or not yours), 429 too many logins (sent by Nginx), 500 server error.

---

## Socket programs (Phase 1)
```
python server.py 0.0.0.0        # listen on all interfaces, port 9000
python client.py <server-ip> hello
```
The server prints the client's IP:port and replies `LOCAL` or `REMOTE`.
