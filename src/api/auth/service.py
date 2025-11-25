from datetime import datetime

from fastapi import Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.datamodels import UserUpdate
from auth.models import User
from core.db import get_session


async def get_user_service(session=Depends(get_session)):
    service = UserService(session)
    return service


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def with_user_from_username(self, username: str, raise_if_none: bool = True):
        query = select(User).where(User.username == username)
        results = await self.db.execute(query)
        user = results.scalar_one_or_none()
        if user is None and raise_if_none:
            raise HTTPException(status_code=404, detail="Could not find user")
        return user

    async def update_user_from_username(self, username: str, payload: UserUpdate) -> User | None:
        user = await self.with_user_from_username(username)
        for var, value in vars(payload).items():
            setattr(user, var, value) if value is not None else None

        user.updated_at = datetime.now().replace(tzinfo=None)
        # force update emit via autoflush
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(user)
        return await self.with_user_from_username(username)

    async def get_latest(self, challenge_id: int, user_id: int) -> User | None:
        result = await self.db.execute(
            select(User)
            .where(User.user_id == user_id, User.challenge_id == challenge_id)
            .order_by(desc(User.submitted_at))
            .limit(1)
        )
        return result.scalars().first()
