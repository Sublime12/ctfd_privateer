from fastapi import FastAPI

from .challenges.challenge_routes import router


def create_app() -> FastAPI:
    new_app = FastAPI(title="Privateer")
    new_app.include_router(router)

    return new_app


app = create_app()


@app.get("/api")
async def root():
    return {"message": "Hello World"}
