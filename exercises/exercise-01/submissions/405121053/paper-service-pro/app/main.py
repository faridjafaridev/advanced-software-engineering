import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routers import auth, papers
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.domain.exceptions import (
    DomainError,
    EmailAlreadyRegistered,
    InvalidCredentials,
    PaperNotFound,
    PermissionDenied,
)

logger = logging.getLogger("app.request")

# Domain error -> HTTP status. Keeps HTTP knowledge OUT of the domain layer.
ERROR_STATUS: dict[type[DomainError], int] = {
    PaperNotFound: 404,
    EmailAlreadyRegistered: 409,
    InvalidCredentials: 401,
    PermissionDenied: 403,
}


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version="2.0.0",
        description="Research paper manager: layered architecture, SQLite, JWT auth.",
    )
    app.include_router(auth.router)
    app.include_router(papers.router)

    @app.exception_handler(DomainError)
    async def domain_error_handler(_: Request, exc: DomainError):
        code = ERROR_STATUS.get(type(exc), 400)
        headers = {"WWW-Authenticate": "Bearer"} if code == 401 else None
        return JSONResponse(status_code=code, content={"detail": str(exc)}, headers=headers)

    @app.middleware("http")
    async def request_logging(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID", uuid.uuid4().hex[:12])
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Request-ID"] = request_id
        logger.info("%s %s -> %s (%.1f ms) rid=%s", request.method, request.url.path,
                    response.status_code, elapsed_ms, request_id)
        return response

    @app.get("/health", tags=["meta"])
    def health():
        return {"status": "ok"}

    return app


app = create_app()
