import logging

import pytest
from fastapi import Depends, Request
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from auth.dependencies import get_user_role, web_session
from core.db import Base

# Replace 'Base' with your SQLAlchemy declarative base
from core.settings import settings
from main import app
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
    async with async_engine.connect() as connection:
        await connection.begin()
        await connection.begin_nested()

        AsyncTestingSessionLocal = async_sessionmaker(
            autoflush=False, bind=connection, class_=AsyncSession
        )

        async with AsyncTestingSessionLocal() as session:

            @event.listens_for(session.sync_session, "after_transaction_end")
            def restart_savepoint(sess, transaction):
                if transaction.nested and not sess.is_active:
                    sess.begin_nested()

            yield session

        await connection.rollback()


@pytest.fixture(scope="function")
async def async_client(async_session):
    # Reset DB to seeded state for this test to avoid state leaking between
    # tests (some tests call commit in endpoints). This ensures a consistent
    # starting dataset per test.
    await truncate_and_seed()

    # Override the dependency for the database session in FastAPI
    async def override_get_session():
        yield async_session

    async def override_web_session(request: Request):
        return {"username": "admin@privateer.localhost", "administrator": True}

    async def override_get_user_role(session: dict = Depends(web_session)):
        return "admin"

    app.dependency_overrides["get_session"] = override_get_session
    app.dependency_overrides[web_session] = override_web_session
    app.dependency_overrides[get_user_role] = override_get_user_role

    # Use httpx.AsyncClient to test the FastAPI app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client

    # Clean up the dependency override
    app.dependency_overrides.clear()
