from fastapi import APIRouter, HTTPException, Request, Response, status
from passlib.context import CryptContext
from pydantic import BaseModel

from api.auth.models.user import User
from api.core.db import DbSession

router = APIRouter(prefix="/api")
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


async def make_session(request: Request, user: User):
    request.state.session["uid"] = user.id
    request.state.session["username"] = user.username
    request.state.mark_session_dirty()
    await request.state.rotate_sid()


@router.post("/login")
async def login(request: Request, body: LoginFormRequest, db: DbSession):
    user = await User.get_user_by_username(db, body.username)
    if not user or not pwd_context.verify(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid authentication")
    await make_session(request, user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
