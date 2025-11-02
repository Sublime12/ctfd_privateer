from fastapi import Depends, FastAPI

from api.challenges import challenge_routes
from dependencies import get_db


def create_app() -> FastAPI:
    """creates the app instance"""
    new_app = FastAPI(title="Privateer", dependencies=[Depends(get_db)])
    new_app.include_router(challenge_routes.router, prefix="/api/challenges")
    return new_app


app = create_app()


@app.get("/api")
async def root():
    """basic endpoint to test that the app is operational"""
    return {"message": "Hello World!"}
