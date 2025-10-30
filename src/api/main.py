from fastapi import FastAPI

from challenges.challenge_routes import router

from sqlalchemy import create_engine
from sqlmodel import SQLModel
import os

engine = create_engine(os.environ["POSTGRES_URL"])


def create_app() -> FastAPI:
    
    try:
        SQLModel.metadata.create_all(engine)
    except Exception as e:
        print(f"Metadata creation failed: {e}")

    with engine.connect()as connection:
        try:
            result = connection.exec_driver_sql("SELECT 1")
            print(result.fetchall())
        except Exception as e:
            print(f"DB connectivity check failed: {e}")
    
    new_app = FastAPI(title="Privateer")
    new_app.include_router(router)
    return new_app


app = create_app()


@app.get("/api")
async def root():
    return {"message": "Hello World"}
