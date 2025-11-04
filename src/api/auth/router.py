from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session

from .models import User

router = APIRouter(prefix="/api")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
DbSession = Annotated[AsyncSession, Depends(get_session)]


def require_user(request: Request):
    uid = request.state.session.get("uid")
    if not uid:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return uid


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=255)


class LoginRequest(BaseModel):
    username: str
    password: str


class MeOut(BaseModel):
    username: str


@router.get("/me", response_model=MeOut)
async def me(request: Request):
    username = request.state.session.get("username")
    if username:
        return {"username": username}
    raise HTTPException(status_code=401, detail="Not authenticated")


@router.post("/login")
async def login(request: Request, body: LoginRequest, db: DbSession):
    user = await User.get_user_by_username(db, body.username)
    if not user or not pwd_context.verify(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid authentication")
    await make_session(request, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


async def make_session(request: Request, user: User):
    request.state.session["uid"] = user.id
    request.state.session["username"] = user.username
    request.state.mark_session_dirty()
    await request.state.rotate_sid()


class UserOut(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(request: Request, body: RegisterRequest, db: DbSession):
    user = await User.get_user_by_username(db, body.username)
    if user:
        raise HTTPException(status_code=401, detail="Username taken")
    user = User(
        username=body.username,
        password_hash=pwd_context.hash(body.password),
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as e:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Username is already taken") from e

    await db.refresh(user)

    await make_session(request, user)

    return user
