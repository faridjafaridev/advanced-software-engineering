# University Course Selection System

# Academic Information

- **Student Name:** Seyed Behrad Mousavi
- **Student Number:** 405119205
- **University:** Islamic Azad University
- **Course:** Advanced Software Engineering (مهندسی نرم‌افزار پیشرفته)
- **Class Schedule:** Mondays, 12:30 PM – 3:00 PM
- **Degree:** Master's Degree – Software Engineering

A small Service-Oriented Architecture (SOA) demo built with **FastAPI**.
Students log in, browse courses, and select / view / remove courses.
There is no registration and no frontend — **Scalar** API documentation is the demo interface.

## Architecture: exactly two independent services

### 1. User Service — `http://127.0.0.1:8001`

Responsible for authentication. Owns `users.db` exclusively.

- `POST /auth/login` — verify `student_number` + `password` (bcrypt); return a JWT.
- `GET /auth/verify` — validate Bearer token (signature + expiration); return `{"user_id": N}`.
- `GET /health` — `{"status": "ok"}`.
- No registration endpoint.

JWT: **PyJWT**, HS256, `sub` = user ID as string, `exp`, lifetime **2 hours**.
The signing secret exists **only inside the User Service**.

### 2. Course Service — `http://127.0.0.1:8002`

Responsible for courses and selections. Owns `courses.db` exclusively (tables `courses`, `course_selections`).
All business endpoints require authentication (except `GET /health`):

- `GET /courses` — list all courses.
- `GET /courses/{course_id}` — course details (404 if missing).
- `POST /my-courses/{course_id}` — select a course for the current student (201; 404 if course missing; **409 on duplicate**).
- `GET /my-courses` — only the current student's selected courses.
- `DELETE /my-courses/{course_id}` — remove the current student's own selection (204; 404 otherwise).
- `GET /health` — `{"status": "ok"}`.

### Communication between services (HTTP REST only)

1. Student sends credentials to **User Service** `POST /auth/login` → JWT.
2. Student sends `Authorization: Bearer <JWT>` to **Course Service**.
3. Course Service forwards the **same** Bearer token to `USER_SERVICE_URL/auth/verify` over HTTP
   (**synchronous HTTPX, 3-second timeout**).
4. User Service validates signature/expiration → returns `user_id`.
5. Course Service uses that `user_id`; it **never** decodes/verifies JWT itself, never reads `users.db`,
   never reads the JWT secret, and never imports User Service code.
6. **User Service returns 401 → Course Service returns 401. User Service unavailable/timeout → Course Service returns 503.**

Each service runs as an independent Python process; they share no code state and no database.

## Data models

**User** (`users`, User Service): `id` int PK · `student_number` string unique · `full_name` string · `password_hash` string (bcrypt).

**Course** (`courses`, Course Service): `id` int PK · `course_code` string unique · `title` string · `instructor` string · `credits` int.

**CourseSelection** (`course_selections`, Course Service, association table only):
`id` int PK · `user_id` int (reference to User Service, **not** a cross-database FK) · `course_id` int FK→`courses.id` ·
`selected_at` datetime · **UNIQUE(user_id, course_id)** (a student cannot select the same course twice).

## Technologies

Python 3.13 · FastAPI · Uvicorn · SQLAlchemy · SQLite · HTTPX · PyJWT · bcrypt · Pydantic · Pytest · scalar-fastapi.

## Installation (Windows, PowerShell)

```powershell
cd "D:\Azad University\Master\Term 1\Professional Software Engineering\Projects\University-course-selection-system"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

(CMD equivalent: `.venv\Scripts\activate.bat` then `pip install -r requirements.txt`.)

## Run both services (two separate terminals)

Terminal 1 — **User Service**:

```powershell
.\.venv\Scripts\python.exe -m uvicorn user_service.main:app --host 127.0.0.1 --port 8001
```

Terminal 2 — **Course Service**:

```powershell
.\.venv\Scripts\python.exe -m uvicorn course_service.main:app --host 127.0.0.1 --port 8002
```

Both must be started from the project root. Databases `users.db` / `courses.db` are created and seeded
automatically; restarts do not duplicate seed data.

### Configuration (optional environment variables)

- `JWT_SECRET_KEY` — JWT signing secret (**User Service only**).
  **Development-only fallback:** `dev-only-insecure-secret-change-me`. Set a long random secret in production.
- `USER_SERVICE_URL` — where Course Service reaches User Service (default `http://127.0.0.1:8001`).
- `USER_SERVICE_DATABASE_URL` / `COURSE_SERVICE_DATABASE_URL` — SQLAlchemy URLs (default `sqlite:///./users.db` / `sqlite:///./courses.db`).

## API documentation (Scalar)

- User Service: **http://127.0.0.1:8001/docs**
- Course Service: **http://127.0.0.1:8002/docs**

## Sample students (no registration)

| Student number | Full name      | Password   |
| -------------- | -------------- | ---------- |
| 40123456       | Behrad Mousavi | student123 |
| 40123457       | Ali Ahmadi     | student456 |

## Sample courses (all 3 credits)

SWE-501 Advanced Software Engineering · SWA-502 Software Architecture · DBS-503 Database Systems ·
DST-504 Distributed Systems · NET-505 Computer Networks · NET-506 Patterns In Software Engineering.

## Demonstration scenario

1. Start User Service (8001) and Course Service (8002).
2. Open **http://127.0.0.1:8001/docs**; `POST /auth/login` with `40123456` / `student123`.
3. Copy `access_token` from the response.
4. Open **http://127.0.0.1:8002/docs**; open the **Authentication** section; select **Bearer**; paste the token (just the token, no `Bearer ` prefix).
5. `GET /courses` → see 5 courses; `GET /courses/{id}` → details.
6. `POST /my-courses/{id}` twice for two courses (second call for the same course returns **409**).
7. `GET /my-courses` → only your selections.
8. `DELETE /my-courses/{id}` → remove one (**204**); `GET /my-courses`.
9. Re-authenticate as `40123457` / `student456` (login on User Service, paste new token); `GET /my-courses` → **empty**; student 1's selections are not visible.
10. **Auth failure:** call Course Service without a token → **401**; with a garbage token → **401**.
11. **User Service unavailable:** stop User Service (Ctrl+C in terminal 1); call Course Service with a token → **503**. (Missing token still returns **401**.) Restart User Service; verify it still works.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Unit tests use temporary SQLite databases; Course Service tests mock HTTP communication with User Service.
