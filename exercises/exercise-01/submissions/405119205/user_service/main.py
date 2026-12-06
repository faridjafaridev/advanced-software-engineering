"""User Service (port 8001).

Responsibilities:
- Authenticate students (verify credentials).
- Generate JWT access tokens.
- Validate tokens for other services via HTTP.

Run:
    .venv\\Scripts\\python.exe -m uvicorn user_service.main:app --port 8001
"""

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from scalar_fastapi import add_scalar_reference

from .database import (
    create_db_engine,
    create_session_factory,
    get_database_url,
    init_db,
    seed_database,
)
from .models import User
from .schemas import LoginRequest, TokenResponse, VerifyResponse
from .security import create_access_token, decode_access_token, verify_password

bearer_scheme = HTTPBearer(auto_error=False)


def create_app(database_url: str | None = None) -> FastAPI:
    engine = create_db_engine(database_url or get_database_url())
    session_factory = create_session_factory(engine)

    # Initialize database + seed sample data at service startup.
    init_db(engine)
    with session_factory() as session:
        seed_database(session)

    # Scalar API documentation at /docs; default Swagger UI + ReDoc disabled.
    app = FastAPI(
        title="User Service",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        openapi_url="/openapi.json",
    )
    app.state.engine = engine
    app.state.session_factory = session_factory
    add_scalar_reference(
        app,
        route="/docs",
        authentication={"preferredSecurityScheme": "HTTPBearer"},
    )

    def get_db(request: Request):
        db: Session = request.app.state.session_factory()
        try:
            yield db
        finally:
            db.close()

    @app.get("/health", tags=["health"])
    def health() -> dict:
        return {"status": "ok"}

    @app.post("/auth/login", response_model=TokenResponse, tags=["auth"])
    def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
        user = (
            db.query(User)
            .filter_by(student_number=payload.student_number)
            .first()
        )
        if user is None or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid student number or password",
            )
        return TokenResponse(access_token=create_access_token(user.id))

    @app.get("/auth/verify", response_model=VerifyResponse, tags=["auth"])
    def verify(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    ) -> VerifyResponse:
        if credentials is None or not credentials.credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )
        try:
            payload = decode_access_token(credentials.credentials)
        except jwt.PyJWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        sub = payload.get("sub")
        try:
            user_id = int(sub)
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token subject",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return VerifyResponse(user_id=user_id)

    return app


app = create_app()
