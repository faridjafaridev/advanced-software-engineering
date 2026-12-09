# HomeFix

## Academic Information

| Field | Value |
|---|---|
| Student Name | Seyed Behrad Mousavi |
| Student Number | 405119205 |
| University | Islamic Azad University |
| Course | Advanced Software Engineering (مهندسی نرم‌افزار پیشرفته) |
| Class Schedule | Mondays, 12:30 PM – 3:00 PM |
| Degree | Master's Degree – Software Engineering |

## Project Topic

HomeFix is a service-oriented home repair booking platform built with Python and Flask. It demonstrates service-oriented architecture (SOA) principles: three independently deployable services, each owning its own SQLite database, communicating only over HTTP/JSON.

It contains exactly **three independent Flask services** and **three independent SQLite databases**:

| Service | Port | Database | Responsibility |
|---|---|---|---|
| Service Catalog | 5001 | `service_catalog/instance/services.db` | Owns the service catalog, pricing, availability, and seed data |
| Booking Management | 5002 | `booking_management/instance/bookings.db` | Owns repair requests, payment simulation, refunds, and lifecycle rules |
| Identity & Access | 5003 | `identity_service/instance/identity.db` | Owns accounts, password hashes, JWT signing, and password recovery |

There is no shared database, no cross-service foreign key, and no Python import between the three services.

## Architecture

```mermaid
flowchart TD
    U[Customer / Admin / Provider]
    I[Identity & Access Service<br/>:5003 identity.db]
    B[Booking Management<br/>:5002 bookings.db]
    C[Service Catalog<br/>:5001 services.db]

    U -->|HTTP + JSON| I
    U -->|HTTP + JSON + Bearer JWT| B
    B -->|GET /auth/verify| I
    B -->|GET /services/{id}| C
```

Booking Management is both a service provider and a service consumer. It consumes Identity & Access for authentication/authorization and Service Catalog for service validation. Service Catalog has no knowledge of bookings, and neither Booking Management nor Service Catalog has access to the JWT signing secret.

## Account roles

| Role | Who | Registration |
|---|---|---|
| `CUSTOMER` | End customers who book repairs | Public `POST /auth/register` |
| `ADMIN` | Staff who confirm bookings | Protected `POST /auth/admin/register` |
| `PROVIDER` | Staff who handle confirmed work | Protected `POST /auth/provider/register` |

All three roles share one `Account` entity and one login endpoint.

## Registration and login

1. Customer registration is public; the server always assigns `CUSTOMER` even if the client submits another role.
2. Admin and provider registration require the `X-Admin-Registration-Key` / `X-Provider-Registration-Key` header. The server assigns the staff role.
3. Emails are normalized to lowercase and must be unique (duplicate → HTTP 409).
4. Passwords are stored only as salted hashes (Werkzeug). Minimum length is 8 characters.
5. `POST /auth/login` returns a JWT:

```json
{
  "access_token": "...",
  "token_type": "bearer",
  "role": "CUSTOMER"
}
```

JWT claims: `sub` (account ID), `role`, `ver` (token version), `exp` (one hour), `iat`. Signed with HS256 using `JWT_SECRET_KEY`, which exists **only** in the Identity & Access Service.

## Forgot password and reset password

1. `POST /auth/forgot-password` always returns the same generic message, whether the email exists or not.
2. A cryptographically random reset token is generated. Only its SHA-256 hash is stored.
3. Tokens expire after 30 minutes, can be used once, and previous unused tokens are invalidated when a new one is issued.
4. `POST /auth/reset-password` verifies the token, updates the password hash, marks the token used, and increments `token_version` so all older JWTs become invalid.

### Email delivery

- If SMTP is configured (`SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM`, optional credentials), the reset instructions are sent by email.
- If SMTP is **not** configured and `APP_ENV=development`, the token is printed to the Identity Service terminal only. This console delivery is **development-only**.
- In production, SMTP must be configured. The reset token is never returned in an HTTP response.

## JWT authentication flow

1. The client logs in at the Identity Service and receives a JWT.
2. The client sends `Authorization: Bearer <JWT>` to Booking Management.
3. Booking Management forwards the same header to `GET /auth/verify` (3-second timeout).
4. Identity returns `account_id`, `role`, `full_name`, `email`, and `phone`.
5. Booking Management authorizes the operation using that verified role and account ID.

Booking Management never verifies JWT signatures locally, never reads `identity.db`, and never sees `JWT_SECRET_KEY`.

## Permissions

Customer-only:

- `POST /repair-requests`
- `GET /repair-requests/{booking_code}`
- `POST /repair-requests/{booking_code}/pay`
- `POST /repair-requests/{booking_code}/complete`
- `POST /repair-requests/{booking_code}/cancel`

Admin-only:

- `GET /admin/repair-requests`
- `PATCH /admin/repair-requests/{booking_id}/status`

Provider-only:

- `GET /provider/repair-requests`
- `POST /provider/repair-requests/{booking_id}/cancel`

A customer can only access their own repair requests. Booking codes are an additional tracking identifier, not the authorization mechanism. Wrong role → HTTP 403. Missing or invalid JWT → HTTP 401. Identity Service unavailable → HTTP 503.

## Entities

### Identity & Access (`identity.db`)

`Account`: `id`, `full_name`, `email` (unique), `phone`, `password_hash`, `role`, `is_active`, `token_version`, `created_at`, `updated_at`.

`PasswordResetToken`: `id`, `account_id`, `token_hash`, `expires_at`, `used_at`, `created_at`.

### Booking Management (`bookings.db`)

`Booking`: `id`, `booking_code`, `customer_id` (logical reference to Account, **not** a cross-database foreign key), `service_id`, `service_name`, `customer_name` snapshot, `phone` snapshot, `address`, `problem_description`, `preferred_date`, `estimated_price`, `status`, `payment_status`, payment/refund/completion/cancellation timestamps, `created_at`.

### Service Catalog (`services.db`)

`Service`: `id`, `name`, `category`, `description`, `base_price`, `estimated_duration`, `is_available`.

## Database ownership rules

1. Each service owns exactly one SQLite database and is the only process that opens it.
2. No cross-service foreign keys; references are logical IDs.
3. No shared Python models or application code between services.

## Currency

All prices and amounts are integers in **Toman (IRT)**. Service base prices must be greater than zero.

## Booking and payment state

Booking statuses: `PENDING`, `CONFIRMED`, `COMPLETED`, `CANCELLED_BY_CUSTOMER`, `CANCELLED_BY_PROVIDER`.

Payment statuses: `UNPAID`, `PAID`, `REFUNDED`.

Main flow:

1. Customer creates a repair request: `PENDING` / `UNPAID`.
2. Admin confirms it: `CONFIRMED` / `UNPAID`.
3. Customer pays (simulated): `CONFIRMED` / `PAID`.
4. Customer confirms completion: `COMPLETED` / `PAID`.

Only the customer can mark a request completed. Admin and Provider cannot.

Cancellation rules:

- Customer cancellation before payment leaves payment `UNPAID`.
- Customer cancellation after payment creates a full simulated refund.
- Provider cancellation requires `CONFIRMED` + `PAID` and creates a full simulated refund.
- No cancellation or refund after `COMPLETED`.
- Terminal states: `COMPLETED`, `CANCELLED_BY_CUSTOMER`, `CANCELLED_BY_PROVIDER`.

Payments and refunds are simulated, not real financial transactions.

## API endpoints

All paths except Service Catalog require `Authorization: Bearer <JWT>` unless stated otherwise.

### Service Catalog (5001)

| Method | Path | Description |
|---|---|---|
| `GET` | `/services` | List available services |
| `GET` | `/services/{service_id}` | Service details or 404 |
| `GET` | `/health` | Health check |

### Booking Management (5002)

Customer:

| Method | Path | Description |
|---|---|---|
| `POST` | `/repair-requests` | Create a repair request |
| `GET` | `/repair-requests/{booking_code}` | Track own repair request |
| `POST` | `/repair-requests/{booking_code}/pay` | Simulated payment |
| `POST` | `/repair-requests/{booking_code}/complete` | Customer confirms completion |
| `POST` | `/repair-requests/{booking_code}/cancel` | Cancel own repair request |

Admin:

| Method | Path | Description |
|---|---|---|
| `GET` | `/admin/repair-requests?status=...` | List/filter requests; booking codes are not returned |
| `PATCH` | `/admin/repair-requests/{booking_id}/status` | Confirm a pending request only |

Provider:

| Method | Path | Description |
|---|---|---|
| `GET` | `/provider/repair-requests?service_id=...&preferred_date=YYYY-MM-DD` | Confirmed and paid requests; booking codes are not returned |
| `POST` | `/provider/repair-requests/{booking_id}/cancel` | Cancel a confirmed, paid request with full simulated refund |

### Identity & Access (5003)

| Method | Path | Description |
|---|---|---|
| `POST` | `/auth/register` | Public customer registration |
| `POST` | `/auth/admin/register` | Admin registration (registration key header) |
| `POST` | `/auth/provider/register` | Provider registration (registration key header) |
| `POST` | `/auth/login` | Shared login for all roles |
| `POST` | `/auth/forgot-password` | Request password reset (generic response) |
| `POST` | `/auth/reset-password` | Reset with a one-time token |
| `GET` | `/auth/verify` | Verify Bearer JWT (used by Booking Management) |
| `GET` | `/health` | Health check |

## API documentation (Scalar)

Each service exposes its own OpenAPI JSON and Scalar UI:

- Service Catalog docs: http://127.0.0.1:5001/docs
- Service Catalog OpenAPI: http://127.0.0.1:5001/openapi.json
- Booking Management docs: http://127.0.0.1:5002/docs
- Booking Management OpenAPI: http://127.0.0.1:5002/openapi.json
- Identity & Access docs: http://127.0.0.1:5003/docs
- Identity & Access OpenAPI: http://127.0.0.1:5003/openapi.json

Booking Management and Identity & Access document the HTTP Bearer authentication scheme.

## Error responses

Errors use one JSON envelope:

```json
{
  "error": {
    "code": "INVALID_STATE",
    "message": "Booking must be paid before completion."
  }
}
```

Status codes: `400` malformed request or invalid reset token, `401` missing/invalid credentials or JWT, `403` wrong role or request ownership, `404` not found, `409` business rule conflict, `422` validation failure, `503` another service unavailable.

## Environment variables

`APP_ENV` (default `development`), `JWT_SECRET_KEY`, `ADMIN_REGISTRATION_KEY`, `PROVIDER_REGISTRATION_KEY`, `IDENTITY_SERVICE_URL`, `SERVICE_CATALOG_URL`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_USE_TLS`.

`JWT_SECRET_KEY` and the registration keys belong to the Identity Service only. Booking Management needs `IDENTITY_SERVICE_URL` and `SERVICE_CATALOG_URL` but no signing or registration secrets. See `.env.example`.

## Local installation (Windows)

Python 3.13 is recommended.

```powershell
python -m pip install -r requirements.txt
```

Generate a local JWT secret:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## Run all three services

Open three terminals from the project root.

Terminal 1 – Service Catalog:

```powershell
python -m service_catalog.app
```

Terminal 2 – Booking Management:

```powershell
$env:IDENTITY_SERVICE_URL = "http://127.0.0.1:5003"
$env:SERVICE_CATALOG_URL = "http://127.0.0.1:5001"
python -m booking_management.app
```

Terminal 3 – Identity & Access:

```powershell
$env:APP_ENV = "development"
$env:JWT_SECRET_KEY = "<your-generated-secret>"
$env:ADMIN_REGISTRATION_KEY = "local-admin-registration-key"
$env:PROVIDER_REGISTRATION_KEY = "local-provider-registration-key"
python -m identity_service.app
```

The registration keys above are **sample development values only**. Never reuse them in production.

Service URLs: http://127.0.0.1:5001, http://127.0.0.1:5002, http://127.0.0.1:5003.

## SMTP setup for production

Set `APP_ENV=production` and configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM`, and (if required) `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS`. Without SMTP in production, forgot-password returns a configuration error instead of silently printing tokens. Real email delivery is only claimed when SMTP is actually configured and reachable.

## Tests

```powershell
python -m pytest -q
```

The suite uses temporary databases and mocked service calls. It covers:

- Service Catalog behavior and idempotent seeding.
- Identity registration, role assignment, staff keys, login, JWT claims and verification.
- Forgot/reset password: generic responses, 30-minute expiry, single use, previous-token invalidation, JWT invalidation, new/old password behavior.
- Booking creation through mocked Catalog and Identity, ownership isolation, role authorization, 401/503 mapping.
- Existing payment, completion, cancellation, and refund scenarios.

## End-to-end testing scenario

With all three services running:

1. Register a customer, admin (registration key), and provider (registration key).
2. Log in as each role and copy the JWTs.
3. Create a repair request as the customer and confirm it with the admin JWT.
4. Pay and complete it with the customer JWT.
5. Create, confirm, and pay a second request, then cancel it as the provider and verify the full simulated refund.
6. Try to read the customer's request with another customer's JWT (expect 403).
7. Call admin/provider endpoints with the wrong role (expect 403) and without a JWT (expect 401).
8. Request a password reset, read the token from the Identity terminal (development), reset the password, and verify old JWTs and the old password are rejected.

A scripted real-HTTP check lives in `scripts/integration_check.py`. It requires all three services to be running, `ADMIN_REGISTRATION_KEY`/`PROVIDER_REGISTRATION_KEY` in the environment, and optionally `IDENTITY_LOG_FILE` pointing at the Identity process output for the password-reset step.

## Security notes

- Passwords and reset tokens are stored only as hashes.
- Reset tokens are random, expire in 30 minutes, and are single-use.
- JWTs are HS256-signed; the secret is only in the Identity Service.
- Registration keys are compared with `hmac.compare_digest`; missing keys deny privileged registration.
- Booking codes are bearer-like tracking secrets and are never returned in admin/provider listings.
- Customer identity fields in request bodies are ignored; the verified JWT is the source of truth.
- Booking codes, API keys, and customer data are not logged by application code. Werkzeug access logging is suppressed in the Booking Management entrypoint because request paths contain booking codes.
- Customer completion is self-attestation: the customer confirms the repair was completed.

## Project layout

```text
service_catalog/
  app.py, database.py, models.py, schemas.py, routes.py, seed.py, errors.py
booking_management/
  app.py, database.py, models.py, schemas.py, routes.py,
  catalog_client.py, identity_client.py, auth.py, errors.py
identity_service/
  app.py, config.py, database.py, models.py, schemas.py, security.py,
  auth.py, email_service.py, routes.py, errors.py
tests/
  conftest.py, test_catalog.py, test_bookings.py, test_identity.py
scripts/
  integration_check.py
requirements.txt
.env.example
README.md
```

SQLite files are created automatically under each service's `instance/` directory and are ignored by Git.
