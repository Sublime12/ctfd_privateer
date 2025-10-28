from fastapi import FastAPI

from api.challenges.challenge_routes import router as challenges_router
from api.scoreboard.scoreboard_routes import router as scoreboard_router


def create_app() -> FastAPI:
    app = FastAPI(title="Privateer")
    app.include_router(challenges_router)
    app.include_router(scoreboard_router)

    return app


app = create_app()


@app.get("/")
async def root():
    return {"message": "Hello World"}
