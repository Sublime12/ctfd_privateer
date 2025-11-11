import pytest
import logging
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

# Replace 'Base' with your SQLAlchemy declarative base
from core.settings import settings
from core.db import Base
from main import app
from httpx import ASGITransport, AsyncClient
from py_pglite import PGliteManager

from scripts.seed import truncate_and_seed


# --- Session-Scoped Engine Fixture ---
@pytest.fixture(scope="session")
def anyio_backend():
    # Use 'anyio' which is often recommended with FastAPI
    return "asyncio"


@pytest.fixture(scope="session")
async def async_engine():
    # Use a separate test database URL!
    engine = create_async_engine(settings.postgres_url.replace("@db:", "@db-test:"), echo=True)
    engine.execution_options(isolation_level="AUTOCOMMIT")

    # 1. Create all tables before the test session starts
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # 1.1 And seed the database
    await truncate_and_seed()
    logging.basicConfig()
    logging.getLogger("sqlAlchemy.engine").setLevel(logging.INFO)

    yield engine

    # 2. Drop all tables after the test session ends
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    # This is important: ensure the engine is properly disposed/closed
    await engine.dispose()


# --- Function-Scoped Session/Client Fixture ---
@pytest.fixture(scope="function")
async def async_session(async_engine):
    # Create a sessionmaker that binds to the engine
    AsyncTestingSessionLocal = async_sessionmaker(
        autoflush=False, bind=async_engine, class_=AsyncSession
    )

    logger = logging.getLogger("uvicorn")
    logger.warn("getting a new async session")
    # Start a transaction for the test
    async with AsyncTestingSessionLocal() as session, session.begin():
        # Yield the session to the test
        yield session
        # This rollback is the magic for test isolation!
        await session.rollback()


@pytest.fixture(scope="function")
async def async_client(async_session):
    # Override the dependency for the database session in FastAPI
    def override_get_session():
        yield async_session

    app.dependency_overrides["get_session"] = override_get_session

    logger = logging.getLogger("uvicorn")
    logger.warn("getting a new async client")

    # Use httpx.AsyncClient to test the FastAPI app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

    # Clean up the dependency override
    del app.dependency_overrides["get_session"]
