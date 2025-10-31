import os

from typing import Annotated

from fastapi import FastAPI, Depends
from challenges.challenge_routes import router
from challenges.challenge_datamodels import Challenge

from sqlmodel import SQLModel, Session, create_engine, select
from database import SessionLocal
from sqlalchemy.orm import  Session


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_db(db: Session = Depends(get_db)):
    statement = select(Challenge).where(Challenge.name == 'Its Alive!')
    result = db.execute(statement)
    if len(result) == 0:
        chal = Challenge(name='Its Alive!')
        db.add(chal)
        db.commit()
        db.refresh(chal)


def create_app() -> FastAPI:
    new_app = FastAPI(title="Privateer")
    new_app.include_router(router)
    return new_app


app = create_app()


@app.get("/api")
async def root(db: Session = Depends(get_db)):
    # This is just to test connectivity
    statement = select(Challenge).where(Challenge.name == 'Its Alive!')
    result = db.execute(statement).scalars().all()
    return {"message": result}
