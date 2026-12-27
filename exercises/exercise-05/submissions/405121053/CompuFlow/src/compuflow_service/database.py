"""
Database configuration and session management.
Implements SQLAlchemy 2.x async patterns for distributed systems.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from compuflow_service.config import Settings, get_settings
from compuflow_service.logging_config import get_logger

logger = get_logger(__name__)

# Base class for all ORM models
Base = declarative_base()


@event.listens_for(Base, "init", propagate=True)
def apply_column_defaults(target, args, kwargs):
    """Fill column defaults when an entity is created, not only on insert."""
    for column in target.__table__.columns:
        default = column.default
        if default is None or column.key in kwargs:
            continue
        if default.is_scalar:
            kwargs[column.key] = default.arg
        elif default.is_callable:
            value = default.arg(None)
            if not isinstance(value, (dict, list)):
                kwargs[column.key] = value


class Database:
    """Database management class with async session handling."""

    def __init__(self, settings: Settings | None = None):
        """Initialize database with settings."""
        if settings is None:
            settings = get_settings()
        self.settings = settings
        self._engine: AsyncEngine | None = None
        self._session_maker: async_sessionmaker | None = None

    def _get_engine(self) -> AsyncEngine:
        """Create and cache the async engine."""
        if self._engine is None:
            url = self.settings.database_url
            if url.startswith("sqlite") and ":memory:" not in url:
                Path(url.split(":///", 1)[1]).parent.mkdir(parents=True, exist_ok=True)
            self._engine = create_async_engine(
                url=self.settings.database_url,
                echo=False,  # Set to True for SQL debugging
                pool_pre_ping=True,
                future=True,
            )
            logger.info("database.engine_created", url=self.settings.database_url)
        return self._engine

    @property
    def engine(self) -> AsyncEngine:
        """Get the async engine (creates if not exists)."""
        return self._get_engine()

    def get_session_maker(self) -> async_sessionmaker:
        """Get or create the session maker."""
        if self._session_maker is None:
            self._session_maker = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
            )
        return self._session_maker

    @asynccontextmanager
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get an async database session with automatic cleanup."""
        session_maker = self.get_session_maker()
        session = session_maker()
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error("database.session_error", error=str(e))
            raise
        finally:
            await session.close()

    async def init_db(self) -> None:
        """Initialize database tables."""
        from compuflow_service.domain import models  # noqa: F401 - Import for model registration
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("database.initialized")

    async def close(self) -> None:
        """Close database connections."""
        if self._engine is not None:
            await self._engine.dispose()
            logger.info("database.connection_closed")


# Global database instance (singleton pattern)
_db_instance: Database | None = None


def get_database(settings: Settings | None = None) -> Database:
    """Get the global database instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database(settings)
    return _db_instance


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI to get database session."""
    db = get_database()
    async with db.get_session() as session:
        yield session
