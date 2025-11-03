from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from passlib.context import CryptContext
from pydantic import BaseModel, Field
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


@router.post("/login")
async def login(request: Request, body: LoginRequest, db: DbSession):
    user = await User.get_user_by_username(db, body.username)
    if not user or not pwd_context.verify(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid authentication")
    request.state.session["uid"] = user.id
    request.state.session["username"] = user.username
    request.state.mark_session_dirty()
    await request.state.rotate_sid()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
