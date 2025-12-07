import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from setup.models.setting import Setting


async def get_discord_webhook(session: AsyncSession) -> str | None:
    result = await session.execute(select(Setting.value).where(Setting.key == "discord"))
    return result.scalar_one_or_none()


async def send_discord_message(session: AsyncSession, content: str) -> None:
    webhook_url = await get_discord_webhook(session)
    if not webhook_url:
        return

    async with httpx.AsyncClient() as client:
        await client.post(webhook_url, json={"content": content})
