from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import update

from auth.models.user import User
from auth.router import DbSession, pwd_context, require_user

router = APIRouter(prefix="/settings")


class ProfileRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    affiliation: str


@router.post("/profile")
async def profile(
    request: Request,
    profile: ProfileRequest,
    db: DbSession,
    uid: Annotated[int, Depends(require_user)],
) -> Response:
    current_username = request.state.session.get("username")
    user = await User.get_user_by_username(db, profile.username)
    if user and user.username == current_username:
        pass
    elif user:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="The username is taken."
        )
    users = User
    stmt = (
        update(users)
        .where(users.id == uid)
        .values(username=profile.username, affiliation=profile.affiliation)
    )
    await db.execute(stmt)
    await db.commit()
    request.state.session["affiliation"] = profile.affiliation
    request.state.session["username"] = profile.username
    request.state.mark_session_dirty()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


@router.post("/password")
async def password(
    request: Request,
    data: ChangePasswordRequest,
    db: DbSession,
    uid: Annotated[int, Depends(require_user)],
) -> Response:
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    if not pwd_context.verify(data.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    if pwd_context.verify(data.new_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password.",
        )

    user.password_hash = pwd_context.hash(data.new_password)

    await db.commit()
    await request.state.rotate_sid()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
