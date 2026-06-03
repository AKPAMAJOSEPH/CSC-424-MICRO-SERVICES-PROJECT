# VUNA Secure Result Management System — Documentation

**CSC 424 — Web Application Technologies · Veritas University, Abuja (VUNA)**
**Session 2025/2026**

Team: Akpama Joseph · Daniel Solomon · Azeezat Lasisi · Abigail Bitrus · Lisa Nina · Valentine Nzekah

---

## 1. What this system is

A secure, microservice-based platform for managing university student results. It
replaces a single monolithic portal with small, independent services that each own
one responsibility and one database, coordinated behind a single API gateway.

The system exposes a **REST API** (testable with Postman) and ships with a
**single-page web frontend** that consumes that API.

### Services
| Service | Responsibility | Port | Database |
|---------|----------------|------|----------|
| Auth Service | Authentication + user management | 8001 | `auth_db` (PostgreSQL) |
| Result Service | Courses + results + GPA | 8002 | `result_db` (PostgreSQL) |
| Notification Service | In-app notifications | 8003 | SQLite |
| API Gateway | Routing, rate limiting, security headers | 80 | — |

### Core ideas
- **JWT authentication** — login returns a signed token containing the user's role;
  every service validates it locally using a shared secret (no shared session store).
- **Role-Based Access Control (RBAC)** — the same endpoint returns different data and
  permits different actions depending on whether the caller is a student, lecturer, or admin.
- **Containerised** — the whole stack starts with one `docker compose up`.

---

## 2. Running the system

### Prerequisites
Docker Desktop (running), and the project folder on disk.

### First-time / fresh start
From the project root (the folder containing `docker-compose.yml`):

```
docker compose up --build
```

This builds the service images, starts both PostgreSQL databases, applies database
migrations, seeds the six demo users and the four courses (with 12 results), and
starts all services behind the gateway.

> **Migrations note:** the three Django apps each need a `migrations/0001_initial.py`.
> If a fresh clone is missing them, generate them once before starting:
> ```
> docker compose run --rm auth_service python manage.py makemigrations authentication
> docker compose run --rm result_service python manage.py makemigrations results
> docker compose run --rm notification_service python manage.py makemigrations notifications
> ```
> Then commit those files so teammates don't hit the same gap.

### Verify it's up
- `docker compose ps` should show all six containers as **Up**.
- Open `http://localhost/health` → `{"status": "healthy", "gateway": "nginx"}`.

### Stop
```
docker compose down        # stop, keep data
docker compose down -v      # stop and wipe databases (fresh seed next start)
```

---

## 3. Using the web frontend

The frontend is a single file, `frontend/index.html`. With the stack running,
**double-click `index.html`** (or open it in any browser). No build step or server is needed.

### What each role sees
- **Student** (e.g. Azeezat) — a read-only transcript of their own results plus a
  cumulative GPA card. Other students' data is never sent to the browser.
- **Lecturer** (Valentine) — two tabs: **Results** (upload a result, edit a score) and
  **My Courses** (create/edit courses she owns). Limited to her assigned courses.
- **Admin** (Akpama / Daniel) — three tabs: **All Results** (upload, edit, delete),
  **Courses** (create, edit, delete), and **Users** (register a user, deactivate a user).

### Actions available in the UI
| Action | Who can do it | Endpoint used |
|--------|---------------|---------------|
| View own results + GPA | Student | `GET /api/results/student/<id>/` |
| View results (filtered) | Lecturer / Admin | `GET /api/results/` |
| Upload a result | Lecturer (own course) / Admin | `POST /api/results/` |
| Edit a score | Lecturer (own) / Admin | `PUT /api/results/<id>/` |
| Delete a result | Admin | `DELETE /api/results/<id>/` |
| Create / edit course | Lecturer (own) / Admin | `POST` / `PUT /api/courses/` |
| Delete course | Admin | `DELETE /api/courses/<id>/` |
| Register a user | Admin | `POST /api/register/` |
| Deactivate a user | Admin | `DELETE /api/users/<id>/` |

If a write fails because the role isn't permitted, the UI shows the API's `403` as a
toast — that's the RBAC working, not a bug.

### Login details
All credentials are listed in [`docs/LOGIN_CREDENTIALS.md`](LOGIN_CREDENTIALS.md).
The full endpoint reference is in [`docs/API_REFERENCE.md`](API_REFERENCE.md).

> **Note on tokens:** the access token lasts 15 minutes. If the page suddenly says a
> session expired, just sign in again.

> **Note on CORS:** the frontend works because the services run with `DEBUG=True`,
> which enables `CORS_ALLOW_ALL_ORIGINS`. If you switch to `DEBUG=False`, add the
> frontend's origin to `CORS_ALLOWED_ORIGINS` in each service's settings, or the
> browser will block the API calls.

---

## 4. Testing with Postman

Postman is the intended tool for exercising the raw API. The short version:

1. **POST** `http://localhost/api/login/`, Body → raw → JSON, paste a user's
   credentials, Send, and copy the `access` token from the response.
2. For any protected request, open the **Authorization** tab → type **Bearer Token** →
   paste the token.
3. Send.

A ready-made demo sequence that highlights RBAC is in `docs/LOGIN_CREDENTIALS.md`.

---

## 5. Project layout

```
university-result-system/
├── docker-compose.yml          # orchestrates all 6 containers
├── gateway/nginx.conf          # routing, rate limits, security headers
├── auth_service/               # Django: users, auth, JWT issuing
├── result_service/             # Django: courses, results, GPA
├── notification_service/       # Django: notifications
├── frontend/index.html         # single-page web UI (this document's frontend)
└── docs/
    ├── DOCUMENTATION.md         # this file
    ├── API_REFERENCE.md         # every endpoint, role, request/response
    └── LOGIN_CREDENTIALS.md     # all demo accounts + Postman quick start
```

---

## 6. Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `relation "..." does not exist` | Missing migration files | Run the `makemigrations` commands in §2, then restart |
| `connection ... refused` on startup | App started before Postgres was ready | Restart; consider adding a `pg_isready` healthcheck to the db services and `depends_on: condition: service_healthy` |
| Frontend shows "Cannot reach the API" | Stack not running, or not on `http://localhost` | Start with `docker compose up`; check `http://localhost/health` |
| Login works but data calls fail in browser | CORS blocked (DEBUG off) | Keep `DEBUG=True` for dev, or set `CORS_ALLOWED_ORIGINS` |
| `401 Unauthorized` mid-session | Access token expired (15 min) | Log in again for a fresh token |
| `403 Forbidden` | Role not permitted for that action | Expected RBAC behaviour — use an account with the right role |
