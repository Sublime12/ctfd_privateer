from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from auth.acl import Action
from auth.decorators import with_acl
from auth.models.user import User
from core.db import get_session

ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}
router = APIRouter(prefix="/auth")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def require_user(request: Request):
    uid = request.state.session.get("uid")
    if not uid:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return uid


class LoginFormRequest(BaseModel):
    username: str
    password: str


class MeOut(BaseModel):
    username: str
    administrator: bool | None = None
    affiliation: str
    team: str | None
    team_captain: bool


async def make_session(request: Request, user: User):
    request.state.session["uid"] = user.id
    request.state.session["username"] = user.username
    request.state.session["affiliation"] = user.affiliation
    request.state.session["administrator"] = user.administrator
    request.state.session["team"] = user.team
    request.state.session["team_captain"] = user.team_captain
    request.state.mark_session_dirty()
    await request.state.rotate_sid()


DbSession = Annotated[AsyncSession, Depends(get_session)]


@router.post("/login", response_model=MeOut)
async def login(request: Request, body: LoginFormRequest, db: DbSession):
    user = await User.get_user_by_username(db, body.username)
    if not user or not pwd_context.verify(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid authentication")
    await make_session(request, user)
    return user


@router.get("/me", response_model=MeOut)
async def me(request: Request, db: DbSession):
    username = request.state.session.get("username")
    affiliation = request.state.session.get("affiliation")
    if username:
        return {
            "username": username,
            "administrator": request.state.session.get("administrator", False),
            "affiliation": affiliation,
            "team": request.state.session.get("team"),
            "team_captain": request.state.session.get("team_captain", False),
        }
    raise HTTPException(status_code=401, detail="Not authenticated")


class UserOut(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=255)


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(request: Request, body: RegisterRequest, db: DbSession):
    user = await register_user_and_login(request, db, body.username, body.password)
    return user


async def register_user_and_login(
    request: Request, db: DbSession, username: str, password: str, admin: bool = False
) -> User:
    existing = await User.get_user_by_username(db, username)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username taken")

    user = User(username=username, password_hash=pwd_context.hash(password), administrator=admin)
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as e:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username taken") from e

    await db.refresh(user)
    await make_session(request, user)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request) -> Response:
    request.state.session.clear()
    request.state.mark_session_dirty()
    await request.state.rotate_sid()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/team", status_code=status.HTTP_200_OK)
@with_acl(ACL)
async def team(request: Request, db: DbSession):
    user_query = await db.execute(
        select(User).where(User.username == request.state.session.get("username"))
    )
    user = user_query.scalars().one()
    if user.team is not None:
        team_query = await db.execute(select(User).where(User.team == user.team))
        return team_query.scalars().all()
    return []
