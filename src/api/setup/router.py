from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from auth.router import register_user_and_login
from core.db import get_session
from setup.models.setting import Setting

router = APIRouter()

DbSession = Annotated[AsyncSession, Depends(get_session)]


class SetupRequest(BaseModel):
    name: str
    description: str
    slogan: str
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=255)
    mode: str


class SetupOut(BaseModel):
    settings: dict[str, str]
    is_setup: bool


@router.get("/setup")
async def is_setup(db: DbSession):
    settings = await Setting.get_all_as_dict(db=db)
    required = {"name", "description", "slogan", "mode"}
    present_nonempty = {k for k, v in settings.items() if isinstance(v, str) and v.strip()}
    is_setup = required.issubset(present_nonempty)

    return SetupOut(settings=settings, is_setup=is_setup)


@router.post("/setup")
async def setup(request: Request, setup: SetupRequest, db: DbSession):
    if setup.mode != "user":
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Le mode peut juste être user",
        )

    await register_user_and_login(request, db, setup.username, setup.password, admin=True)
    name = Setting(key="name", value=setup.name)
    desc = Setting(key="description", value=setup.description)
    slogan = Setting(key="slogan", value=setup.slogan)
    mode = Setting(key="mode", value=setup.mode)
    db.add_all([name, desc, slogan, mode])
    print("setup: ")
    print("setup: ")
    print("setup: ")
    await db.commit()
    await db.refresh(desc)
    await db.refresh(slogan)

    return Response(status_code=status.HTTP_201_CREATED)
