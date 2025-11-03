from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from redis import asyncio as aioredis
from sqlalchemy import text

import auth
import challenge
import scoreboard
from auth.session import RedisSessionMiddleware
from core.db import Base, engine
from core.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    await app.state.redis.ping()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with engine.connect() as conn:
        await conn.execute(text("select 1"))

    try:
        yield
    finally:
        await app.state.redis.close()
        await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Privateer", lifespan=lifespan)

    app.add_middleware(RedisSessionMiddleware)

    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router)
    app.include_router(challenge.router)
    app.include_router(scoreboard.router)

    return app


app = create_app()


@app.get("/api")
async def root(request: Request):
    session = getattr(request.state, "session", {}) or {}
    username = session.get("username") or "World"
    return {"message": f"Hello {username}"}
