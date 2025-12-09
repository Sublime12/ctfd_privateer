from contextlib import suppress
from datetime import datetime

from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.datamodels import UserUpdate
from auth.models import User
from core.db import get_session
from notifications.broadcaster import manager as notifications_manager


async def get_user_service(session=Depends(get_session)):
    service = UserService(session)
    return service


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def update_from_pyd(self, user_sql, pyd_model):
        """
        Small utility method that will find all fields that were set in the router
        on the given pydantic model and update the fields on the SQL user object
        accordingly.
        """
        for field in pyd_model.model_fields_set:
            setattr(user_sql, field, getattr(pyd_model, field))

    async def with_user_from_username(self, username: str, raise_if_none: bool = True):
        query = select(User).where(User.username == username)
        results = await self.db.execute(query)
        user = results.scalar_one_or_none()
        if user is None and raise_if_none:
            raise HTTPException(status_code=404, detail="Could not find user")
        return user

    async def update_user_from_username(self, username: str, payload: UserUpdate) -> User | None:
        user = await self.with_user_from_username(username)
        old_team = getattr(user, "team", None)
        self.update_from_pyd(user, payload)
        user.updated_at = datetime.now().replace(tzinfo=None)
        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(user)
        with suppress(Exception):
            new_user = await self.with_user_from_username(username)
            new_team = getattr(new_user, "team", None)
            if new_team and new_team != old_team:
                with suppress(Exception):
                    await notifications_manager.update_meta_for_username(
                        username, {"team": new_team}
                    )

                payload = {"type": "team_member_joined", "team": new_team, "username": username}
                with suppress(Exception):
                    await notifications_manager.broadcast(payload)

        return await self.with_user_from_username(username)
