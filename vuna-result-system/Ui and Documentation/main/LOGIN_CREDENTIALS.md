# VUNA Result Portal — Login Credentials & Postman Quick Reference

All accounts below are created automatically by the `seed_data` command when the
system starts. No manual registration is needed for testing. Passwords are stored
hashed (PBKDF2-SHA256); the plain-text values here are only for logging in during
testing and demos.

> **Base URL through the Docker NGINX gateway:** `http://localhost`
> Every request below assumes the stack is running (`docker compose up`).
> If you ever bypass the gateway and call a service directly, auth is on `:8001`,
> results on `:8002`, notifications on `:8003`.

---

## How to log in (any account)

1. Method: **POST**
2. URL: `http://localhost/api/login/`
3. Body tab → **raw** → **JSON**
4. Paste the JSON for the person you want (below) and click **Send**.
5. From the response, copy the `data.tokens.access` string — that is your Bearer token
   for every other request. It expires after **15 minutes**; log in again for a fresh one.

---

## Students

Students can view **only their own** results and GPA. They cannot upload results or view other users.

### Azeezat Lasisi — `student` · Matric VUG/CSC/22/1001 · user id 1
```json
{
    "email": "azeezat.lasisi@veritas.edu.ng",
    "password": "VunaStudent1"
}
```

### Abigail Bitrus — `student` · Matric VUG/CSC/22/1002 · user id 2
```json
{
    "email": "abigail.bitrus@veritas.edu.ng",
    "password": "VunaStudent2"
}
```

### Lisa Nina — `student` · Matric VUG/CSC/22/1003 · user id 3
```json
{
    "email": "lisa.nina@veritas.edu.ng",
    "password": "VunaStudent3"
}
```

---

## Lecturer

A lecturer can upload and edit results **for their own courses only**, and create/edit those courses.
Cannot delete results or manage user accounts.

### Valentine Nzekah — `lecturer` · Staff VUNA/STAFF/CSC/001 · user id 4
```json
{
    "email": "valentine.nzekah@veritas.edu.ng",
    "password": "VunaLecturer1"
}
```
> All four seeded courses (CSC424, CSC411, CSC421, CSC415) are assigned to Valentine,
> so this account can manage all 12 seeded results.

---

## Admins

Admins have full create / read / update / delete access across all results, courses, and users.

### Akpama Joseph — `admin` · Staff VUNA/ADMIN/001 · user id 5
```json
{
    "email": "akpama.joseph@veritas.edu.ng",
    "password": "VunaAdmin1"
}
```

### Daniel Solomon — `admin` · Staff VUNA/ADMIN/002 · user id 6
```json
{
    "email": "daniel.solomon@veritas.edu.ng",
    "password": "VunaAdmin2"
}
```

---

## Quick credential table

| Name | Role | Login email | Password | User ID | Matric / Staff ID |
|------|------|-------------|----------|:------:|-------------------|
| Azeezat Lasisi | student | azeezat.lasisi@veritas.edu.ng | VunaStudent1 | 1 | VUG/CSC/22/1001 |
| Abigail Bitrus | student | abigail.bitrus@veritas.edu.ng | VunaStudent2 | 2 | VUG/CSC/22/1002 |
| Lisa Nina | student | lisa.nina@veritas.edu.ng | VunaStudent3 | 3 | VUG/CSC/22/1003 |
| Valentine Nzekah | lecturer | valentine.nzekah@veritas.edu.ng | VunaLecturer1 | 4 | VUNA/STAFF/CSC/001 |
| Akpama Joseph | admin | akpama.joseph@veritas.edu.ng | VunaAdmin1 | 5 | VUNA/ADMIN/001 |
| Daniel Solomon | admin | daniel.solomon@veritas.edu.ng | VunaAdmin2 | 6 | VUNA/ADMIN/002 |

---

## Suggested demo sequence (shows RBAC clearly)

1. **Log in as Valentine (lecturer)** → `GET http://localhost/api/results/` → returns all 12 results for her courses.
2. **Log in as Azeezat (student)** → `GET http://localhost/api/results/` → returns only her 4 results.
3. Still as Azeezat → `GET http://localhost/api/users/` → **403 Forbidden** (admin-only).
4. Still as Azeezat → `POST http://localhost/api/results/` → **403 Forbidden** (students can't upload).
5. **Log in as Akpama (admin)** → `GET http://localhost/api/users/` → returns all 6 users.

Same URLs, different tokens, different results — that is Role-Based Access Control.
