import os
from collections.abc import AsyncIterator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from core.settings import settings

Base = declarative_base()
metadata = Base.metadata

echo_logs = os.getenv("ENVIRONMENT", "production") == "development"

engine = create_async_engine(
    settings.postgres_url,
    pool_pre_ping=True,
    echo=echo_logs,
)


def get_sync_engine():
    """
    the generate schemas would like to access this
    """
    # were going to rebuild the settings to make sure it uses
    # raw postgre_url to connect with the sync driver
    url_pieces = settings.postgres_url.split(":")[1:]
    url_pieces.insert(0, "postgresql+psycopg2")
    return create_engine(":".join(url_pieces))


SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
        await session.commit()
