import itertools
import logging
from datetime import UTC, datetime

from fastapi import HTTPException
from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from challenge.models import Challenge as ChallengeDB

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)


class ChallengeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.logger = logging.getLogger("uvicorn")

    async def with_challenge(self, id: int):
        async for db in self.db:
            chal = await db.get(ChallengeDB, id)
            print('got chal')
            if chal is None:
                raise HTTPException(status_code=404, detail="Challenge not found")
            return chal

    async def list_challenges(self, include_hidden: bool = False) -> list[Challenge]:
        query = select(ChallengeDB)
        if not include_hidden:
            query = query.where(ChallengeDB.visible).order_by(ChallengeDB.id)
        async for db in self.db:
            results = await db.execute(query)
        return [Challenge.model_validate(c) for c in results.scalars()]

    async def create_challenge(self, payload: ChallengeCreate) -> Challenge | None:
        async for db in self.db:
            result = await db.execute(
                insert(ChallengeDB)
                .values(
                    name=payload.name,
                    description=payload.description,
                    tags=payload.tags,
                    points=payload.points,
                    flag=payload.flag,
                    visible=True,
                )
                .returning(ChallengeDB)
            )
        return Challenge.model_validate(result.scalars().one())

    async def get_challenge(self, cid: int) -> Challenge | None:
        chal = await self.with_challenge(id=cid)
        print(Challenge.model_validate(chal))
        return Challenge.model_validate(chal)

    async def update_challenge(self, cid: int, payload: ChallengeUpdate) -> Challenge | None:
        chal = await self.with_challenge(id=cid)

        for var, value in vars(payload).items():
            setattr(chal, var, value) if value is not None else None

        chal.updated_at = datetime.now(UTC)
        # force update emit via autoflush
        async for db in self.db:
            db.flush()
            await db.commit()
            chal = await self.with_challenge(id=cid)
        return Challenge.model_validate(chal)

    async def delete_challenge(self, cid: int) -> bool:
        chal = await self.with_challenge(id=cid)
        async for db in self.db:
            await db.delete(chal)
            await db.flush()
            await db.commit()
        return True
