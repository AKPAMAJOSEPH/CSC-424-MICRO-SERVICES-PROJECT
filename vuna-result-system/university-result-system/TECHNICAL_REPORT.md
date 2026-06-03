# Technical Report: Secure University Result Management System

**Course:** CSC 424 - Web Application Technologies
**Assignment:** Authentication, Authorization, JWT & OAuth Practical

---

## 1. Introduction

This report documents the design, development, and deployment of a secure, microservice-based University Result Management System. The system provides RESTful APIs for user registration, authentication via JSON Web Tokens (JWT), role-based access control (RBAC), and academic result management. The architecture follows microservice principles with independent services communicating through a centralized NGINX API gateway.

---

## 2. System Architecture

### 2.1 Microservice Architecture Approach

The application is decomposed into four independent services, each with a single responsibility:

**Auth Service (Port 8001)** handles user registration, login, JWT token issuance, password hashing, and user profile management. It owns the User database and is the sole issuer of JWT tokens.

**Result Service (Port 8002)** manages academic courses and student results. It validates JWT tokens independently using a shared signing key, enforces RBAC based on token claims, and maintains its own PostgreSQL database for course and result records.

**Notification Service (Port 8003)** provides in-app notification capabilities. Lecturers and admins can send notifications to students (for example, when results are published). It uses SQLite for lightweight storage and validates JWT tokens using the same shared key.

**API Gateway (NGINX, Port 80)** serves as the single entry point for all client requests. It handles request routing to the appropriate service, applies rate limiting, injects security headers, and forwards authentication headers to downstream services.

### 2.2 Advantages of Microservices Over Monolithic Architecture

The microservice approach provides several advantages over a monolithic design for this system.

Independent deployment allows each service to be updated, scaled, or restarted without affecting others. If the Notification Service needs maintenance, the Auth and Result services continue operating.

Technology flexibility means each service can use the database best suited to its needs. The Auth Service uses PostgreSQL for relational user data, while the Notification Service uses SQLite for simpler storage requirements.

Fault isolation ensures that a failure in one service does not cascade to others. If the Result Service encounters an error, authentication continues functioning normally.

Scalability is granular: during examination result publication, the Result Service can be scaled horizontally (more containers) without scaling the Auth Service.

Team autonomy enables different developers to work on different services simultaneously with minimal coordination, following well-defined API contracts.

### 2.3 Service Communication Workflow

All client requests enter through the NGINX API Gateway on port 80. NGINX inspects the URL path and routes the request to the appropriate upstream service. For example, `/api/login/` routes to the Auth Service, while `/api/results/` routes to the Result Service.

The `Authorization: Bearer <token>` header is forwarded by NGINX using `proxy_set_header Authorization $http_authorization`. Each downstream service independently decodes and validates the token.

Services do not communicate directly with each other in this implementation. The Result Service references users by their `user_id` (an integer from the JWT claims) rather than querying the Auth Service's database. This decoupling is a key microservice principle.

---

## 3. Authentication Flow

### 3.1 Registration

When a user registers via `POST /api/register/`, the Auth Service validates the input (email format, password complexity, role-specific fields), hashes the password using Django's PBKDF2 with SHA256 algorithm (600,000 iterations by default), and stores the user record. Passwords are never stored in plain text.

### 3.2 Login and Token Generation

On login via `POST /api/login/`, the Auth Service authenticates credentials using the custom email-based backend. Upon success, it generates a JWT token pair using SimpleJWT:

The **access token** (15-minute lifetime) contains claims: `user_id`, `email`, `role`, `full_name`, and `token_type: "access"`. This token is used for authenticating API requests.

The **refresh token** (7-day lifetime) is used to obtain a new access token without re-entering credentials. Refresh tokens are rotated on use and blacklisted after rotation to prevent replay attacks.

### 3.3 JWT Token Validation Between Services

All services share the same `JWT_SECRET_KEY` for symmetric HS256 signing. When the Result Service receives a request with a Bearer token, it uses PyJWT to decode the token with the shared key.

```python
payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=['HS256'])
```

If decoding succeeds and the `token_type` is `"access"`, a lightweight `ServiceUser` object is created from the claims. This object provides `request.user.id`, `request.user.role`, and `request.user.email` to the view layer without any database query or network call to the Auth Service.

If the token is expired, malformed, or signed with a different key, PyJWT raises an exception and the request is rejected with a `401 Unauthorized` response.

### 3.4 Token Refresh Flow

When the access token expires (after 15 minutes), the client sends the refresh token to `POST /api/token/refresh/`. The Auth Service validates the refresh token, issues a new access token, rotates the refresh token (issuing a new one and blacklisting the old), and returns the new token pair.

---

## 4. Authorization: Role-Based Access Control (RBAC)

### 4.1 Role Definitions

The system defines three roles stored in the User model and embedded in JWT claims:

**Student** can view their own results and GPA, view their profile, and receive notifications. They cannot view other students' results, upload or edit results, or manage courses or users.

**Lecturer** can upload and edit results for courses assigned to them, create and manage their own courses, send notifications to students, and view their profile. They cannot access results for courses they are not assigned to, delete results or courses, or manage user accounts.

**Admin** has unrestricted access to all system functions including managing all users (list, view, deactivate), managing all courses and results (full CRUD), viewing any student's results, and performing system administration.

### 4.2 Permission Enforcement

RBAC is enforced at the view level using custom DRF permission classes. For example, `IsLecturerOrAdmin` checks `request.user.role in ('lecturer', 'admin')`. The `CanManageResults` permission additionally verifies that a lecturer's `user_id` matches the `lecturer_id` on the course, ensuring lecturers can only manage their own courses.

For the Result Service, the role is extracted directly from the JWT token claims rather than from a database lookup, making authorization stateless and fast.

---

## 5. API Gateway: Routing and Security

### 5.1 NGINX Configuration

The API Gateway performs four functions:

**Request Routing** maps URL prefixes to upstream services. `/api/register/`, `/api/login/`, `/api/profile/`, and `/api/users/` route to the Auth Service. `/api/results/` and `/api/courses/` route to the Result Service. `/api/notifications/` routes to the Notification Service.

**Rate Limiting** uses two zones: `auth_limit` at 5 requests per second for authentication endpoints (preventing brute-force attacks) and `api_limit` at 20 requests per second for general API endpoints.

**Security Headers** are injected into every response: `X-Content-Type-Options: nosniff` prevents MIME sniffing, `X-Frame-Options: DENY` prevents clickjacking, `Strict-Transport-Security` enables HSTS for HTTPS enforcement, and `X-XSS-Protection` enables browser XSS filtering.

**Request Size Limiting** caps request bodies at 10MB via `client_max_body_size`, preventing oversized payload attacks.

### 5.2 HTTPS Awareness

While the development setup uses HTTP on port 80, the system is HTTPS-ready. NGINX is configured with HSTS headers, and adding TLS requires only placing certificate files and adding an `ssl` server block. In production, all JWT tokens must be transmitted over HTTPS to prevent interception.

---

## 6. Security Implementation

### 6.1 Password Security

Passwords are hashed using Django's default PBKDF2-SHA256 with 600,000 iterations. The `set_password()` method automatically salts and hashes; `check_password()` handles constant-time comparison to prevent timing attacks. Password validation enforces minimum 8 characters, at least one uppercase letter, one lowercase letter, and one digit. Django's built-in validators also check against common passwords and user attributes.

### 6.2 Input Validation

All input is validated through DRF serializers before reaching the database. Email addresses are normalized to lowercase. Course codes are normalized to uppercase. Scores are validated to the 0-100 range. Academic years must match the YYYY/YYYY format. String fields are stripped of whitespace. The custom exception handler ensures validation errors return structured JSON without exposing internal details.

### 6.3 Secure Error Handling

A custom exception handler wraps all error responses in a consistent envelope:
```json
{
    "success": false,
    "status_code": 400,
    "errors": { "field": ["error message"] }
}
```
Unhandled exceptions return a generic "An unexpected error occurred" message with a 500 status code, preventing stack traces or internal paths from leaking to clients.

### 6.4 Proper HTTP Status Codes

The API uses semantically correct status codes: 200 OK for successful reads and updates, 201 Created for successful resource creation, 400 Bad Request for validation errors, 401 Unauthorized for missing or invalid tokens, 403 Forbidden for insufficient permissions, 404 Not Found for missing resources, and 500 Internal Server Error for unexpected failures.

---

## 7. Database Design

### 7.1 Auth Service Database (PostgreSQL)

The User table stores: `id`, `email` (unique, indexed), `password` (hashed), `first_name`, `last_name`, `role`, `matric_number` (unique, nullable), `staff_id` (unique, nullable), `department`, `is_active`, `is_staff`, and `date_joined`.

### 7.2 Result Service Database (PostgreSQL)

The Course table stores: `id`, `code` (unique with academic_year and semester), `title`, `credit_units`, `department`, `semester`, `academic_year`, `lecturer_id` (integer reference), and `created_at`.

The Result table stores: `id`, `course_id` (foreign key), `student_id` (integer reference), `student_matric`, `score`, `grade` (auto-calculated), `uploaded_by` (integer reference), `created_at`, and `updated_at`. A unique constraint on (`course`, `student_id`) prevents duplicate results.

### 7.3 Cross-Service Data References

Rather than foreign keys across databases (which would violate microservice boundaries), services reference users by their integer `user_id` from JWT claims. This maintains service independence while preserving referential intent.

---

## 8. Deployment with Docker

### 8.1 Container Architecture

Docker Compose orchestrates six containers: two PostgreSQL databases (auth_db, result_db), three Django application services (auth_service, result_service, notification_service), and one NGINX gateway (api_gateway).

Each Django service uses a multi-stage Dockerfile based on `python:3.11-slim`, installs only necessary system packages (libpq-dev for PostgreSQL), and runs under Gunicorn with multiple workers for production-grade concurrency.

### 8.2 Service Startup

Docker Compose manages service dependencies. Database containers start first, followed by the Auth Service (which other services reference), then the Result and Notification services, and finally the NGINX gateway.

Each service runs migrations automatically on startup via the `sh -c "python manage.py migrate && gunicorn ..."` command pattern.

---

## 9. Conclusion

This system demonstrates a complete implementation of secure RESTful API design principles using microservice architecture. The JWT-based authentication with shared signing keys enables stateless, cross-service authorization. Role-based access control ensures that students, lecturers, and admins access only the resources appropriate to their roles. The NGINX API gateway provides a unified entry point with security hardening. Docker containerization ensures consistent, reproducible deployment across environments.
