from fastapi import FastAPI
from auth.session import RedisSessionMiddleware
from auth.routes import auth_router
from api.challenges.challenge_routes import router
from core.settings import settings
import redis
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.from_url(settings.redis_url, decode_responses=True)
    try:
        await app.state.redis.ping()
    except Exception as e:
        raise RuntimeError(f"Failed to connect to Redis at {settings.REDIS_URL}: {e}")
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
    return app

app = create_app()


@app.get("/api")
async def root():
    return {"message": "Hello World"}
