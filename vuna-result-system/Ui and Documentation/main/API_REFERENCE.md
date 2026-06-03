# VUNA Secure Result Management System — API Reference

**Version:** 1.0 · **Session:** 2025/2026
**Base URL (via NGINX gateway):** `http://localhost`

This document describes every HTTP endpoint exposed by the system, the role(s)
permitted to call it, the request body it expects, and the response it returns.

---

## 1. Conventions

### Authentication
All endpoints except `register`, `login`, `token/refresh`, and the health checks
require a **JWT access token** in the request header:

```
Authorization: Bearer <access_token>
```

You obtain the token from `POST /api/login/`. The token carries the user's `role`
in its claims, so each service can enforce permissions without calling back to the
Auth Service. Access tokens expire after **15 minutes**; refresh tokens after **7 days**.

### Standard response envelope
Successful responses share a common shape:
```json
{ "success": true, "data": { ... } }
```
List endpoints add a `count`. Errors use:
```json
{ "success": false, "errors": { "detail": "message" } }
```

### HTTP status codes
| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 400 | Bad request / validation error |
| 401 | Missing or expired token |
| 403 | Authenticated, but role not permitted |
| 404 | Resource not found |
| 500 | Server error |

### Roles
| Role | Capability summary |
|------|--------------------|
| `student` | View own results & GPA only |
| `lecturer` | Upload/edit results & manage courses **for own courses** |
| `admin` | Full CRUD on results, courses, and users |

---

## 2. Authentication & User Management Service
Routed by the gateway to `auth_service` (port 8001).

### 2.1 Register a user
`POST /api/register/` — **Public**

Request:
```json
{
    "email": "new.student@veritas.edu.ng",
    "first_name": "New",
    "last_name": "Student",
    "password": "NewStudent1",
    "password_confirm": "NewStudent1",
    "role": "student",
    "matric_number": "VUG/CSC/22/2001",
    "department": "Computer Science"
}
```
Notes: password must be ≥8 chars with at least one uppercase, one lowercase, and one digit.
Students require `matric_number`; lecturers/admins require `staff_id`.

Response `201`:
```json
{ "success": true, "message": "User registered successfully.",
  "data": { "id": 7, "email": "new.student@veritas.edu.ng", "role": "student", "full_name": "New Student" } }
```

### 2.2 Login
`POST /api/login/` — **Public**

Request:
```json
{ "email": "valentine.nzekah@veritas.edu.ng", "password": "VunaLecturer1" }
```
Response `200`:
```json
{
  "success": true,
  "message": "Login successful.",
  "data": {
    "user": { "id": 4, "email": "valentine.nzekah@veritas.edu.ng", "role": "lecturer", "full_name": "Valentine Nzekah" },
    "tokens": { "access": "<jwt>", "refresh": "<jwt>" }
  }
}
```

### 2.3 Refresh access token
`POST /api/token/refresh/` — **Public**

Request:
```json
{ "refresh": "<refresh_token>" }
```
Response `200`: a new `access` token.

### 2.4 Get own profile
`GET /api/profile/` — **Any authenticated user**

Response `200`: `data` includes id, email, names, role, matric_number/staff_id, department, is_active, date_joined.

### 2.5 List users
`GET /api/users/` — **Admin only**

Response `200`: `{ "success": true, "count": 6, "data": [ {user}, ... ] }`.
A non-admin token receives `403`.

### 2.6 Retrieve / deactivate a user
`GET /api/users/<id>/` — **Admin only** → returns one user.
`DELETE /api/users/<id>/` — **Admin only** → soft-deletes (sets `is_active=false`); the account can no longer log in.

---

## 3. Result Management Service
Routed by the gateway to `result_service` (port 8002).

### 3.1 List courses
`GET /api/courses/` — **Any authenticated user**
Lecturers receive only their assigned courses; students and admins receive all.

Response `200`: `{ "success": true, "count": 4, "data": [ {course}, ... ] }`.

### 3.2 Create a course
`POST /api/courses/` — **Lecturer or Admin**

Request:
```json
{
    "code": "CSC430",
    "title": "Distributed Systems",
    "credit_units": 3,
    "department": "Computer Science",
    "semester": "second",
    "academic_year": "2025/2026",
    "lecturer_id": 4
}
```
For a lecturer caller, `lecturer_id` is set automatically to their own id.
`academic_year` must match `YYYY/YYYY`.

### 3.3 Course detail / update / delete
`GET /api/courses/<id>/` — **Any authenticated user**
`PUT /api/courses/<id>/` — **Lecturer (own course) or Admin** — partial update allowed.
`DELETE /api/courses/<id>/` — **Admin only**.

### 3.4 List results
`GET /api/results/` — **Any authenticated user**

Role-filtered:
- `student` → only their own results
- `lecturer` → results for courses they teach
- `admin` → all results

Response `200`: `{ "success": true, "count": 12, "data": [ {result}, ... ] }`.
A result object includes `course_code`, `course_title`, `credit_units`,
`student_matric`, `score`, and an auto-calculated `grade`.

### 3.5 Upload a result
`POST /api/results/` — **Lecturer (own course) or Admin**

Request:
```json
{
    "course": 1,
    "student_id": 2,
    "student_matric": "VUG/CSC/22/1002",
    "score": 84.5
}
```
`grade` is calculated server-side from `score` (A ≥70, B ≥60, C ≥50, D ≥45, E ≥40, else F).
A student token here returns `403`.

### 3.6 Bulk upload results
`POST /api/results/bulk/` — **Lecturer or Admin**

Request:
```json
{
  "results": [
    { "course": 1, "student_id": 1, "student_matric": "VUG/CSC/22/1001", "score": 73 },
    { "course": 2, "student_id": 1, "student_matric": "VUG/CSC/22/1001", "score": 66 }
  ]
}
```
Max 200 per batch. Response lists `created` and any per-row `errors`.

### 3.7 Result detail / edit / delete
`GET /api/results/<id>/` — **Any authenticated user** (students only their own, else `403`).
`PUT /api/results/<id>/` — **Lecturer (own course) or Admin** — edits `score`; grade recalculates.
```json
{ "score": 90 }
```
`DELETE /api/results/<id>/` — **Admin only**.

### 3.8 Student transcript + GPA
`GET /api/results/student/<student_id>/` — **The student themselves, or an Admin**

Response `200`:
```json
{
  "success": true,
  "count": 4,
  "gpa": 4.5,
  "total_credit_units": 12,
  "data": [ {result}, ... ]
}
```
GPA uses grade points A=5, B=4, C=3, D=2, E=1, F=0, weighted by credit units.

---

## 4. Notification Service
Routed by the gateway to `notification_service` (port 8003).

### 4.1 List / create notifications
`GET /api/notifications/` — **Any authenticated user** → notifications addressed to them.
`POST /api/notifications/` — create a notification.

### 4.2 Mark as read
`POST /api/notifications/<id>/read/` — marks one notification read.

### 4.3 Unread count
`GET /api/notifications/unread/` — returns the count of unread notifications for the caller.

---

## 5. Gateway & health

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | NGINX gateway liveness — returns `{"status":"healthy","gateway":"nginx"}` |
| `GET /api/health/` (per service) | Individual service health |

The gateway also applies rate limiting (5 req/s on auth endpoints, 20 req/s on API
endpoints) and injects security headers (X-Frame-Options, HSTS, X-Content-Type-Options,
XSS-Protection, Referrer-Policy).

---

## 6. Endpoint summary

| Method | Path | Allowed roles |
|--------|------|---------------|
| POST | `/api/register/` | Public |
| POST | `/api/login/` | Public |
| POST | `/api/token/refresh/` | Public |
| GET | `/api/profile/` | Any authenticated |
| GET | `/api/users/` | Admin |
| GET/DELETE | `/api/users/<id>/` | Admin |
| GET | `/api/courses/` | Any authenticated |
| POST | `/api/courses/` | Lecturer / Admin |
| GET | `/api/courses/<id>/` | Any authenticated |
| PUT | `/api/courses/<id>/` | Lecturer (own) / Admin |
| DELETE | `/api/courses/<id>/` | Admin |
| GET | `/api/results/` | Any authenticated (role-filtered) |
| POST | `/api/results/` | Lecturer (own) / Admin |
| POST | `/api/results/bulk/` | Lecturer / Admin |
| GET | `/api/results/<id>/` | Any authenticated (own for students) |
| PUT | `/api/results/<id>/` | Lecturer (own) / Admin |
| DELETE | `/api/results/<id>/` | Admin |
| GET | `/api/results/student/<id>/` | Student (self) / Admin |
| GET/POST | `/api/notifications/` | Any authenticated |
| POST | `/api/notifications/<id>/read/` | Any authenticated |
| GET | `/api/notifications/unread/` | Any authenticated |
