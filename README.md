# LabNet: Campus Lab Subnets and PC Availability

Computer Networks, Project 01, Phase 1 (Backend, Database & Sockets), ITU Lahore.

| Member | Roll number |
|---|---|
| Noor Fatima | BSCS25006 |
| Aisha Atif | BSCS25110 |

LabNet plans an IP subnet for every campus computer lab (VLSM) and shows students which lab PCs are
**free**, **busy**, **reserved** or **offline**, so they can book a free PC for 15 minutes. Each lab PC runs a
small agent that checks in every 30 seconds; the server places the PC in its lab from the IP address of that
connection.

## Project structure

```
backend/
  app/
    main.py          FastAPI app, error handlers, connection log, background task
    config.py        settings loaded from .env
    database.py      SQLAlchemy engine and session
    models.py        tables: users, access_logs, campus, labs, pcs, heartbeats, bookings
    schemas.py       Pydantic input models
    security.py      bcrypt, JWT, Fernet, PC keys
    deps.py          current user and admin checks (401 / 403)
    netinfo.py       client IP and LOCAL/REMOTE origin
    vlsm.py          VLSM subnet planner
    logic.py         PC status rules and IP-to-lab detection
    services.py      status helpers and booking expiry
    routers/         system, auth, admin, labs, heartbeat
  create_admin.py    creates the first admin user
  test_vlsm.py       planner tests
  requirements.txt
agent/
  agent.py           PC agent (heartbeat every 30 s)
  sim_pcs.py         simulated PCs for a demo
sockets/
  server.py          TCP server on port 9000, replies LOCAL or REMOTE
  client.py          TCP client
.env.example         template for .env (never commit .env)
```

## Setup

Requirements: Python 3.12 and PostgreSQL 16, with PostgreSQL listening on 127.0.0.1:5432 only.

1. Create the database (in `psql` as the `postgres` user):

   ```sql
   CREATE USER planner_user WITH PASSWORD 'choose-a-password';
   CREATE DATABASE planner_db OWNER planner_user;
   ```

2. Create `.env` from the template and fill in the values:

   ```bash
   cp .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(48))"                       # JWT_SECRET
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # FERNET_KEY
   ```

   Put the database password in `DATABASE_URL` and the laptop's LAN IP in `SERVER_IP`.
   Keep `COOKIE_SECURE=false` until HTTPS is set up in Phase 3.

3. Install and run the backend:

   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate          # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python create_admin.py <admin-email> <admin-password>
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

   The API is at `http://<server-ip>:8000/api/v1/` and the interactive docs at `http://<server-ip>:8000/docs`.

## Frontend (Phase 2)

Vue 3 + Vite with vue-router and plain `fetch`, in `frontend/`. Needs Node.js 20.19 or newer.

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173, /api is proxied to http://127.0.0.1:8000
npm run build      # production build in frontend/dist (copied to VM1)
```

The frontend only uses relative URLs (`/api/v1/...`): Vite forwards them in development and Nginx on VM1
forwards them on the VMs. Deployment steps for the VMs are in `deploy/vm1/` and `deploy/vm2/`.

## Main API routes

| Route | Methods | Access | Purpose |
|---|---|---|---|
| `/api/v1/health` | GET | public | Hostname, server IP, database reachable |
| `/api/v1/whoami` | GET | public | Client IP and port, server IP, local or remote |
| `/api/v1/auth/register`, `/login`, `/logout` | POST | public | Accounts; login sets an HttpOnly JWT cookie |
| `/api/v1/auth/me`, `/change-password` | GET, POST | logged in | Current user; change password |
| `/api/v1/labs`, `/api/v1/labs/{id}/pcs` | GET | logged in | Labs with PC status counts; PCs in a lab |
| `/api/v1/bookings` | GET, POST, DELETE | logged in | Book a free PC for 15, 30 or 60 minutes with a purpose; list or cancel |
| `/api/v1/admin/campus` | GET, PUT | admin | Campus address block |
| `/api/v1/admin/labs` | GET, POST, PATCH, DELETE | admin | Manage labs |
| `/api/v1/admin/plan` | POST | admin | Run the VLSM planner |
| `/api/v1/admin/pcs` | GET, POST, DELETE | admin | Register PCs (key shown once) |
| `/api/v1/admin/users`, `/logs`, `/stats`, `/bookings` | GET | admin | Users, connection log, statistics, all bookings |
| `/api/v1/heartbeat` | POST | PC key | Agent check-in (`X-PC-Key` header) |

All responses use one format: `{"success": ..., "data": ..., "error": ...}`. Invalid input returns 400,
not logged in 401, wrong role 403.

## Socket programs

```bash
cd sockets
python server.py 127.0.0.1     # tests 1 and 2 (loopback only)
python server.py 0.0.0.0       # tests 3 and 4 (every interface)
python client.py <server-ip>
```

| Test | Server binds to | Client connects to | Client runs on | Expected |
|---|---|---|---|---|
| 1 | 127.0.0.1 | 127.0.0.1 | same PC | Connected, LOCAL |
| 2 | 127.0.0.1 | server LAN IP | other PC | Not reachable (refused) |
| 3 | 0.0.0.0 | server LAN IP | same PC | Connected, LOCAL |
| 4 | 0.0.0.0 | server LAN IP | other PC | Connected, REMOTE |

If test 4 fails, allow TCP port 9000 (and 8000 for the API) in the server's firewall.

## PC agent

On a lab PC, after the admin has registered it with `POST /api/v1/admin/pcs`:

```bash
python agent/agent.py --server http://<server-ip>:8000 --key <pc-key>
```

For a demo, `--interval 5`, `--force-logged-in yes` and `--force-idle 700` show each status quickly.

## Tests

```bash
cd backend
python test_vlsm.py
```

## Security

- Passwords are hashed with bcrypt; the phone number is encrypted at rest with Fernet.
- JWT (HS256, 20 minutes) is sent only in an HttpOnly, SameSite=strict cookie.
- Secrets come from `.env`, which is listed in `.gitignore` and never committed.
- PostgreSQL accepts connections from 127.0.0.1 only.


## Phase 2: VM Deployment

The application is deployed using two Ubuntu Server virtual machines connected through a Host-only network.

### Network Architecture

| Component | VM1 | VM2 |
|---|---|---|
| Responsibility | Frontend and Nginx | Backend and Database |
| Static IP | `192.168.6.10` | `192.168.6.20` |
| Network | `192.168.6.0/24` | `192.168.6.0/24` |
| Main Service | Nginx | Gunicorn + FastAPI |
| Port | 80 | 8000 |
| Database | — | PostgreSQL (local only) |

### VM2: Backend Deployment (Noor)

- Ubuntu Server 24.04
- Hostname: `bscs25006-api`
- Static IP: `192.168.6.20`
- PostgreSQL 16 configured locally.
- Database: `planner_db`
- Backend deployed using Gunicorn with Uvicorn workers.
- Backend managed by systemd service: `labnet-backend`.
- Backend listens on `192.168.6.20:8000`.

Useful endpoints:

- Health: `http://192.168.6.20:8000/api/v1/health`
- API documentation: `http://192.168.6.20:8000/docs`
- Client information: `http://192.168.6.20:8000/api/v1/whoami`

### VM1: Frontend and Nginx Deployment (Aisha)

- Ubuntu Server configuration.
- Static IP: `192.168.6.10`.
- Vue frontend production build.
- Nginx installation and configuration.
- Nginx serves the frontend files.
- Nginx forwards `/api/` requests to `http://192.168.6.20:8000`.
- Local hostname configuration for `api.lab.local`.

### Integration Testing

After configuring both VMs, the following tests will be performed:

1. Verify VM1-to-VM2 network connectivity.
2. Verify backend health API through Nginx.
3. Open the frontend through VM1.
4. Test user registration and login.
5. Test booking and other API requests.
6. Verify client IP forwarding using `/api/v1/whoami`.
7. Verify logout and authentication.

Both VMs must be running and connected to the same Host-only network during integration testing.

**Note:** VM1 deployment and final integration tests must be verified before marking them complete.