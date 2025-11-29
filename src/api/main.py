import argparse
import asyncio
import inspect
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from redis import asyncio as aioredis
from sqlalchemy import text

from auth.router import router as auth_router
import orchestration
import scoreboard
import setting
import setup
import submission
import summary
import team
from auth.session import RedisSessionMiddleware
from challenge.router import router as challenge_router
from core.db import Base, engine
from core.settings import settings
from notifications import router as notifications_router
from scripts.generate_schemas import generate_database_schema
from scripts.seed import seed, truncate, truncate_and_seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    res = app.state.redis.ping()

    if inspect.isawaitable(res):
        await res

    default_upload_dir = Path(__file__).resolve().parent / "uploads" / "challenges"
    upload_dir = Path(os.getenv("CHALLENGE_UPLOAD_PATH", str(default_upload_dir)))
    upload_dir.mkdir(parents=True, exist_ok=True)

    if os.getenv("ENVIRONMENT") != "testing":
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
    app = FastAPI(title="Privateer", lifespan=lifespan, docs_url="/swagger", root_path="/api")

    app.add_middleware(RedisSessionMiddleware)
    app.include_router(auth_router)
    app.include_router(summary.router)
    app.include_router(setting.router)
    app.include_router(setup.router)
    app.include_router(challenge_router)
    app.include_router(scoreboard.router)
    app.include_router(submission.router)
    app.include_router(orchestration.router)
    app.include_router(team.router)
    app.include_router(notifications_router)

    return app


def check_scripts(script):
    """
    Check if we want to run a script, i.e. seeding.
    This method will bail out before running the app if so.
    """
    if script is None:
        return

    script_handlers = {"truncate": truncate, "seed": seed, "regenerate_db": truncate_and_seed}

    handler = script_handlers[script]

    if handler is None:
        all_scripts = ", ".join([k for k, _ in script_handlers])
        print(f"script must be one of {all_scripts}")
        sys.exit(1)
    else:
        asyncio.run(handler())
        sys.exit(0)


def generate_schemas():
    """
    Generate db and entity schemas
    """
    generate_database_schema()
    sys.exit(0)


# check args, we might bail out before running the app
PROG_DESC = "Runs the app, unless the script argument is sent"
parser = argparse.ArgumentParser(description=PROG_DESC)
parser.add_argument("-s", "--script", required=False)
parser.add_argument("--schemas", action=argparse.BooleanOptionalAction)
cli_args = vars(parser.parse_known_args()[0])
check_scripts(cli_args["script"])

if cli_args["schemas"]:
    generate_schemas()

app = create_app()


@app.get("/")
async def root(request: Request):
    session = getattr(request.state, "session", {}) or {}
    username = session.get("username") or "World"
    return {"message": f"Hello {username}"}
