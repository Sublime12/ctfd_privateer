from fastapi import APIRouter, HTTPException, Request, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import update

from auth.models.user import User
from auth.router import DbSession

router = APIRouter(prefix="/settings")


class ProfileRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    affiliation: str


@router.post("/profile")
async def profile(request: Request, profile: ProfileRequest, db: DbSession) -> Response:
    user = User.get_user_by_username(db, profile.username)
    if user:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="The username is taken."
        )

    uid = request.state.session.get("uid")
    users = User
    stmt = update(users).where(users.id == uid).values(username=profile.username)
    db.add(stmt)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
