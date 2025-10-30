import os

from typing import Annotated

from fastapi import FastAPI, Depends
from challenges.challenge_routes import router
from challenges.challenge_datamodels import Challenge

from sqlmodel import SQLModel, Session, create_engine, select


engine = create_engine(os.environ["POSTGRES_URL"])


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def migrate_db():
    SQLModel.metadata.create_all(engine)

def seed_db(session: SessionDep):
    statement = select(Challenge).where(Challenge.name == 'Its Alive!')
    result = session.exec(statement)
    if len(result) == 0:
        chal = Challenge(name='Its Alive!')
        session.add(chal)
        session.commit()
        session.refresh(chal)


def create_app() -> FastAPI:
    try:
        migrate_db()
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


@app.on_event("startup")
def on_startup():
    migrate_db()


@app.get("/api")
async def root(session: SessionDep):
    #This is just to test connectivity
    statement = select(Challenge).where(Challenge.name == 'Its Alive!')
    result = session.exec(statement)
    return {"message": result[0]}
