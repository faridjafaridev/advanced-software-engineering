"""
Test configuration and fixtures for CompuFlow Service.
"""

import asyncio
import os
import tempfile
from typing import AsyncGenerator

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

# Use a temporary database for tests
TEST_DB_PATH = tempfile.mktemp(suffix=".db")
TEST_DATABASE_URL = f"sqlite+aiosqlite:///{TEST_DB_PATH}"

# Create test engine
engine: AsyncEngine | None = None
async_session_maker: async_sessionmaker | None = None


@pytest.fixture(scope="session")
def event_loop_policy():
    """Override default event loop policy for asyncio mode."""
    policy = asyncio.get_event_loop_policy()
    return policy


@pytest.fixture(scope="session", autouse=True)
async def setup_database():
    """Set up the test database before running tests."""
    global engine, async_session_maker

    # Create engine
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
    )

    # Create session maker
    async_session_maker = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    # Create all tables
    async with engine.begin() as conn:
        # Import models to register them
        from compuflow_service.domain import models  # noqa: F401

        from compuflow_service.database import Base
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Cleanup
    if engine:
        await engine.dispose()

    # Remove test database file
    if os.path.exists(TEST_DB_PATH):
        os.unlink(TEST_DB_PATH)


@pytest.fixture
async def session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as db:
        yield db
        await db.rollback()


@pytest.fixture
def test_settings(tmp_path):
    from compuflow_service.config import Settings

    return Settings(
        _env_file=None,
        environment="testing",
        database_url=f"sqlite+aiosqlite:///{(tmp_path / 'test.db').as_posix()}",
    )


@pytest.fixture
def client(test_settings):
    """FastAPI test client with its own empty database."""
    from fastapi.testclient import TestClient

    from compuflow_service import database
    from compuflow_service.main import create_app

    database._db_instance = None
    with TestClient(create_app(test_settings)) as test_client:
        yield test_client
    database._db_instance = None


# Import models at module level for fixture use
from compuflow_service.domain import models  # noqa: E402