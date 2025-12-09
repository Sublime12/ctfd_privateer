from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from setup.models import Setting


async def get_settings_service(session=Depends(get_session)):
    service = SettingsService(session)
    return service


class SettingsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, setting_name: str) -> Setting | None:
        """
        Returns a setting
        """
        statement = select(Setting).where(Setting.key == setting_name)
        results = await self.db.execute(statement)
        return results.scalar_one_or_none()
