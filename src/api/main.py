import os
from contextlib import asynccontextmanager

import anyio
from fastapi import FastAPI, Request
from redis import asyncio as aioredis
from sqlalchemy import create_engine
from sqlmodel import SQLModel

from auth.routes import auth_router
from auth.session import RedisSessionMiddleware
from challenges.challenge_routes import router as challenges_router
from core.settings import settings
from scoreboard.scoreboard_routes import router as scoreboard_router

DB_URL = (
    getattr(settings, "postgres_url", None)
    or getattr(settings, "database_url", None)
    or os.environ.get("POSTGRES_URL")
)
engine = create_engine(DB_URL) if DB_URL else None


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    try:
        await app.state.redis.ping()
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Redis at {settings.redis_url}: {e}") from e

    if engine is not None:
        try:
            await anyio.to_thread.run_sync(SQLModel.metadata.create_all, engine)

            def _check_db():
                with engine.connect() as connection:
                    connection.exec_driver_sql("SELECT 1")

            await anyio.to_thread.run_sync(_check_db)
        except Exception as e:
            print(f"Database initialization/connectivity failed: {e}")
    else:
        print("Warning: No DB URL configured (set core.settings or POSTGRES_URL)")

    try:
        yield
    finally:
        if hasattr(app.state, "redis"):
            await app.state.redis.close()


def create_app() -> FastAPI:
    app = FastAPI(title="Privateer", lifespan=lifespan)

    app.add_middleware(RedisSessionMiddleware)

    app.include_router(auth_router)
    app.include_router(challenges_router)
    app.include_router(scoreboard_router)

    return app


app = create_app()


@app.get("/api")
async def root(request: Request):
    session = getattr(request.state, "session", {}) or {}
    username = session.get("username") or "World"
    return {"message": f"Hello {username}"}
