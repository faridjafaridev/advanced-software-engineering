"""
Main application entry point for CompuFlow Service.
Implements FastAPI application setup with dependency injection.
"""

import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware

from compuflow_service.api.routes import api_router
from compuflow_service.config import Settings, get_settings
from compuflow_service.database import Database, get_database
from compuflow_service.logging_config import configure_logging, get_logger

logger = get_logger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    if settings is None:
        settings = get_settings()

    # Configure logging
    configure_logging(settings)

    # Create FastAPI app
    app = FastAPI(
        title=settings.service_name,
        version=settings.service_version,
        description="Component & Distributed Inventory/Catalog Service",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        openapi_tags=[
            {"name": "health", "description": "Health check endpoints"},
            {"name": "components", "description": "Component registry operations"},
            {"name": "inventory", "description": "Inventory management operations"},
            {"name": "nodes", "description": "Distributed node management"},
        ],
    )

    # Add middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    
    # Register routes
    app.include_router(api_router)

    # NOTE: IDMiddleware removed due to starlette version incompatibility

    # Register exception handlers
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """Handle HTTP exceptions with structured error responses."""
        logger.error("http_error", path=request.url.path, status_code=exc.status_code, detail=exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "HTTPError",
                "message": exc.detail,
                "timestamp": exc.timestamp if hasattr(exc, "timestamp") else None,
            },
        )

    @app.exception_handler(Exception)
    async def internal_exception_handler(request: Request, exc: Exception):
        """Handle unexpected exceptions with structured error responses."""
        logger.exception("internal_error", path=request.url.path, error=str(exc))
        return JSONResponse(
            status_code=500,
            content={
                "error": "InternalError",
                "message": "An unexpected error occurred",
                "details": str(exc) if settings.environment == "development" else None,
            },
        )

    # Startup and shutdown events
    @app.on_event("startup")
    async def startup_event():
        """Initialize application resources on startup."""
        logger.info("service.starting", service=settings.service_name, version=settings.service_version)

        # Initialize database
        db = get_database(settings)
        await db.init_db()
        logger.info("service.database_initialized")

        logger.info("service.started", service=settings.service_name)

    @app.on_event("shutdown")
    async def shutdown_event():
        """Clean up application resources on shutdown."""
        logger.info("service.stopping", service=settings.service_name)

        # Close database connections
        db = get_database(settings)
        await db.close()
        logger.info("service.database_closed")

        logger.info("service.stopped", service=settings.service_name)

    return app


# Create the application instance
app = create_app()


def run():
    """Run the application using uvicorn."""
    settings = get_settings()

    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        workers=settings.workers,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    run()
