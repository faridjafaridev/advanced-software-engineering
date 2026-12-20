
نام و نام خانوادگی: پرهام نظری 

شماره‌ی دانشجویی: 405121053

زبان برنامه‌نویسی و نسخه: Python - FastApi 

روش اجرای برنامه: uv run fastapi dev main.py

دانشجو ارشد مهندسی  نرم افزار ترم یک کلاس مهندسی  نرم افزار  پیشرفته 


# Paper Service

A research-paper manager exposed as a REST API.
Python 3.10+ · FastAPI · SQLAlchemy 2 · SQLite · Alembic · JWT · pytest · Docker.



## Quick start
```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt  # runtime + test tools (use requirements.txt for runtime only)
cp .env.example .env                 # Windows: copy .env.example .env
alembic upgrade head                 # create the SQLite schema
python -m scripts.seed               # optional demo data (demo@example.com / demo-password)
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs (Swagger UI). Click **Authorize** after logging in.

## Quality checks
```bash
pytest --cov=app --cov-report=term-missing
ruff check .
```

## Docker
```bash
docker build -t paper-service .
docker run -p 8000:8000 -v paper_data:/data -e SECRET_KEY=$(openssl rand -hex 32) paper-service
```

## Endpoints
| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | /api/v1/auth/register | - | create account |
| POST | /api/v1/auth/login | - | get JWT (form: username=email, password) |
| GET | /api/v1/auth/me | yes | current user |
| GET | /api/v1/papers | - | search `q`, filter `tag`/`year`, `sort_by`, `order`, `limit`, `offset` |
| GET | /api/v1/papers/stats | - | aggregates: per year, top tags, top authors |
| GET | /api/v1/papers/{id} | - | one paper |
| POST | /api/v1/papers | yes | create |
| PATCH | /api/v1/papers/{id} | owner | partial update |
| DELETE | /api/v1/papers/{id} | owner | delete |

## Layout
```
app/
  core/          config (env), logging, security (bcrypt + JWT)
  domain/        entities + business errors (no framework imports)
  db/            SQLAlchemy base, ORM models, engine/session
  repositories/  abstract ports + SQLAlchemy adapters
  services/      business rules (PaperService, AuthService)
  api/           routers, Pydantic schemas, dependency injection
  main.py        app factory, error mapping, request-logging middleware
migrations/      Alembic migrations
tests/           API tests + service unit tests (fake repository)
scripts/seed.py  demo data
```
