from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from redis import asyncio as aioredis

from auth.routes import auth_router
from auth.session import RedisSessionMiddleware
from challenges.challenge_routes import router
from challenges.challenge_routes import router as challenges_router
from core.settings import settings
from scoreboard.scoreboard_routes import router as scoreboard_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    try:
        await app.state.redis.ping()
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Redis at {settings.redis_url}: {e}") from e
    try:
        yield
    finally:
        if hasattr(app.state, "redis"):
            await app.state.redis.close()


def create_app() -> FastAPI:
    app = FastAPI(title="Privateer", lifespan=lifespan)
    app.add_middleware(RedisSessionMiddleware)
    app.include_router(router)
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
