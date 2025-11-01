from fastapi import FastAPI

from challenges.challenge_routes import router as challenges_router
from scoreboard.scoreboard_routes import router as scoreboard_router


def create_app() -> FastAPI:
    new_app = FastAPI(title="Privateer")
    new_app.include_router(challenges_router)
    new_app.include_router(scoreboard_router)

    return new_app


app = create_app()


@app.get("/api")
async def root():
    return {"message": "Hello World"}
