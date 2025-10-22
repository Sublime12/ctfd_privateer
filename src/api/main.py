from fastapi import FastAPI
from challenges.challenge_routes import router
app = FastAPI()

def create_app() -> FastAPI:
    app = FastAPI(title="Privateer")
    app.include_router(router)

    return app
app = create_app()

@app.get("/")
async def root():
    return {
        "message": "Hello World"
    }
