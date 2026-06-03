# Secure University Result Management System

**CSC 424 - Web Application Technologies Practical Assignment**

A microservice-based RESTful API for managing university student results, built with Django REST Framework, JWT authentication (SimpleJWT), Role-Based Access Control (RBAC), PostgreSQL, Docker, and NGINX API Gateway.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                   NGINX API Gateway                     │
│              (Routing, Rate Limiting, HTTPS)             │
│                     Port 80 / 443                        │
└────────┬──────────────┬──────────────┬──────────────────┘
         │              │              │
    ┌────▼────┐   ┌─────▼─────┐  ┌────▼────────┐
    │  Auth   │   │  Result   │  │ Notification │
    │ Service │   │  Service  │  │   Service    │
    │ :8001   │   │  :8002    │  │   :8003      │
    └────┬────┘   └─────┬─────┘  └──────────────┘
         │              │
    ┌────▼────┐   ┌─────▼─────┐
    │ Auth DB │   │ Result DB │
    │ Postgres│   │ Postgres  │
    └─────────┘   └───────────┘
```

### Services

| Service | Port | Responsibility |
|---------|------|----------------|
| **API Gateway (NGINX)** | 80 | Routes requests, rate limiting, security headers |
| **Auth Service** | 8001 | Registration, login, JWT tokens, user management |
| **Result Service** | 8002 | Courses, results CRUD, GPA calculation |
| **Notification Service** | 8003 | In-app notifications for result events |

### Service Communication

- The **Auth Service** issues JWT tokens with embedded role claims (`role`, `email`, `user_id`).
- Other services validate tokens independently using the **shared JWT signing key** (symmetric HS256).
- No service-to-service database sharing; each has its own database.
- The **API Gateway** forwards the `Authorization` header to downstream services.

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend Framework | Django 5.1 + Django REST Framework 3.15 |
| Database | PostgreSQL 15 |
| Authentication | SimpleJWT (HS256, shared signing key) |
| API Gateway | NGINX 1.25 |
| Containerization | Docker + Docker Compose |
| Password Hashing | Django PBKDF2 (default, NIST-compliant) |
| API Testing | Postman |

---

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Git

### 1. Clone and Start

```bash
git clone <repository-url>
cd university-result-system
docker-compose up --build
```

### 2. Create a Superuser (Admin)

```bash
docker-compose exec auth_service python manage.py createsuperuser
```

### 3. Test the API

The gateway is available at `http://localhost`. Individual services are also exposed:

- Auth: `http://localhost:8001/api/`
- Results: `http://localhost:8002/api/`
- Notifications: `http://localhost:8003/api/`

---

## API Documentation

### Authentication Endpoints

#### Register User
```
POST /api/register/
Content-Type: application/json

{
    "email": "student@university.edu",
    "first_name": "Amaka",
    "last_name": "Obi",
    "password": "SecurePass1",
    "password_confirm": "SecurePass1",
    "role": "student",
    "matric_number": "VUG/CSC/22/1001",
    "department": "Computer Science"
}
```

**Roles:** `student`, `lecturer`, `admin`
- Students require `matric_number`
- Lecturers/Admins require `staff_id`

#### Login
```
POST /api/login/
Content-Type: application/json

{
    "email": "student@university.edu",
    "password": "SecurePass1"
}
```

**Response:**
```json
{
    "success": true,
    "data": {
        "user": { "id": 1, "email": "...", "role": "student" },
        "tokens": {
            "access": "<jwt_access_token>",
            "refresh": "<jwt_refresh_token>"
        }
    }
}
```

#### Refresh Token
```
POST /api/token/refresh/
Content-Type: application/json

{
    "refresh": "<refresh_token>"
}
```

#### Get Profile (Protected)
```
GET /api/profile/
Authorization: Bearer <access_token>
```

### User Management Endpoints (Admin Only)

```
GET    /api/users/          - List all users
GET    /api/users/<id>/     - Get specific user
DELETE /api/users/<id>/     - Deactivate user
```

### Course Endpoints

```
GET    /api/courses/          - List courses (filtered by role)
POST   /api/courses/          - Create course (Lecturer/Admin)
GET    /api/courses/<id>/     - Course detail
PUT    /api/courses/<id>/     - Update course (Lecturer/Admin)
DELETE /api/courses/<id>/     - Delete course (Admin only)
```

**Create Course Example:**
```
POST /api/courses/
Authorization: Bearer <lecturer_access_token>
Content-Type: application/json

{
    "code": "CSC424",
    "title": "Web Application Technologies",
    "credit_units": 3,
    "department": "Computer Science",
    "semester": "second",
    "academic_year": "2025/2026"
}
```

### Result Endpoints

```
GET    /api/results/                    - List results (role-filtered)
POST   /api/results/                    - Upload result (Lecturer/Admin)
POST   /api/results/bulk/               - Bulk upload (Lecturer/Admin)
GET    /api/results/<id>/               - Result detail
PUT    /api/results/<id>/               - Edit result (Lecturer/Admin)
DELETE /api/results/<id>/               - Delete result (Admin only)
GET    /api/results/student/<id>/       - Student transcript + GPA
```

**Upload Result Example:**
```
POST /api/results/
Authorization: Bearer <lecturer_access_token>
Content-Type: application/json

{
    "course": 1,
    "student_id": 2,
    "student_matric": "VUG/CSC/22/1001",
    "score": 78.5
}
```

**Bulk Upload Example:**
```
POST /api/results/bulk/
Authorization: Bearer <lecturer_access_token>
Content-Type: application/json

{
    "results": [
        {"course": 1, "student_id": 2, "student_matric": "VUG/CSC/22/1001", "score": 78.5},
        {"course": 1, "student_id": 3, "student_matric": "VUG/CSC/22/1002", "score": 65.0}
    ]
}
```

### Notification Endpoints

```
GET    /api/notifications/              - List user's notifications
POST   /api/notifications/              - Send notification (Lecturer/Admin)
PATCH  /api/notifications/<id>/read/    - Mark as read
GET    /api/notifications/unread/       - Unread count
```

### Health Checks

```
GET /health                          - Gateway health
GET /api/health/                     - Per-service health (via gateway routing)
```

---

## RBAC Permission Matrix

| Action | Student | Lecturer | Admin |
|--------|---------|----------|-------|
| Register/Login | Yes | Yes | Yes |
| View own profile | Yes | Yes | Yes |
| View own results | Yes | - | - |
| Upload results | No | Own courses | All |
| Edit results | No | Own courses | All |
| Delete results | No | No | Yes |
| Manage courses | No | Own courses | All |
| List all users | No | No | Yes |
| Deactivate users | No | No | Yes |
| Send notifications | No | Yes | Yes |

---

## JWT Token Details

| Property | Value |
|----------|-------|
| Algorithm | HS256 (HMAC-SHA256) |
| Access Token TTL | 15 minutes |
| Refresh Token TTL | 7 days |
| Signing Key | Shared across services |
| Custom Claims | `user_id`, `role`, `email`, `full_name` |

### Cross-Service Token Validation

```
Client ──► NGINX Gateway ──► Result Service
                                  │
                            Decode JWT with
                            shared secret key
                                  │
                            Extract role claim
                                  │
                            Enforce RBAC
```

Each downstream service independently validates the JWT without calling back to the Auth Service, using the same `JWT_SECRET_KEY`.

---

## Security Measures

1. **Password Hashing** - Django's PBKDF2 with SHA256 (600,000 iterations)
2. **JWT Authentication** - Short-lived access tokens (15 min), rotatable refresh tokens
3. **Input Validation** - DRF serializer validation on all endpoints
4. **RBAC** - Role claims in JWT enforced at every endpoint
5. **Rate Limiting** - NGINX limits: 5 req/s on auth, 20 req/s on API
6. **Security Headers** - X-Content-Type-Options, X-Frame-Options, HSTS, XSS Protection
7. **HTTPS Awareness** - HSTS header set, ready for TLS termination at NGINX
8. **Secure Error Handling** - Custom exception handler prevents stack trace leaks
9. **CORS** - Configurable allowed origins
10. **Soft Deletes** - Users are deactivated, not deleted

---

## Project Structure

```
university-result-system/
├── docker-compose.yml              # Orchestrates all services
├── .env.example                    # Environment variables template
├── .gitignore
├── gateway/
│   └── nginx.conf                  # API Gateway configuration
├── auth_service/                   # Authentication + User Management
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── auth_service/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── authentication/
│       ├── models.py               # Custom User model with roles
│       ├── serializers.py          # Registration, login, profile
│       ├── views.py                # API views
│       ├── permissions.py          # RBAC permission classes
│       ├── backends.py             # Email authentication backend
│       ├── utils.py                # Custom exception handler
│       ├── urls.py
│       └── admin.py
├── result_service/                 # Result Management
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── result_service/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── results/
│       ├── models.py               # Course + Result models
│       ├── authentication.py       # JWT cross-service validation
│       ├── serializers.py
│       ├── views.py                # CRUD with RBAC
│       ├── permissions.py
│       ├── utils.py
│       ├── urls.py
│       └── admin.py
├── notification_service/           # Notification Service
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── manage.py
│   ├── notification_service/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── notifications/
│       ├── models.py
│       ├── authentication.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       └── admin.py
└── TECHNICAL_REPORT.md
```

---

## Testing with Postman

1. **Register** users with different roles (student, lecturer, admin)
2. **Login** to get access tokens
3. Add `Authorization: Bearer <token>` header to protected requests
4. **Create courses** as a lecturer
5. **Upload results** for students
6. **View results** as a student (only own results visible)
7. **Refresh token** when access token expires (15 min)

Import the collection: all endpoints follow the base URL `http://localhost/api/`.
