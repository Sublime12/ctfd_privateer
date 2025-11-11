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

# keeping for copying over to test DB
_store: dict[int, Challenge] = {
    1: Challenge(
        name="challenge 1",
        description="First challenge",
        tags=["easy", "intro"],
        points=100,
        flag="flag{challenge1}",
        id=1,
        visible=True,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    2: Challenge(
        name="challenge 2",
        description="Second challenge",
        tags=["medium"],
        points=200,
        flag="flag{challenge2}",
        id=2,
        visible=False,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    3: Challenge(
        name="challenge 3",
        description="""
            Duis magna ligula, posuere a suscipit vel, volutpat quis elit. Cras vel \
            mi luctus, mollis orci ac, sagittis diam. Vivamus facilisis metus ac \
            elementum egestas. Quisque sit amet sapien iaculis, lobortis urna \
            in, porta tellus. Sed pulvinar mauris ac tempus lacinia. Praesent cursus \
            tempus elit ac congue. Ut fermentum mauris sit amet risus vulputate, ac \
            egestas urna vestibulum. In hac habitasse platea dictumst. Aliquam erat \
            volutpat. Sed a blandit neque, in finibus ante.\
        """,
        tags=["hard", "easy", "small"],
        points=300,
        flag="flag{challenge3}",
        id=3,
        visible=True,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    4: Challenge(
        name="challenge 4",
        description="Fourth challenge",
        tags=["easy", "fun"],
        points=150,
        flag="flag{challenge4}",
        id=4,
        visible=True,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    5: Challenge(
        name="challenge 5",
        description="Fifth challenge",
        tags=["medium", "puzzle"],
        points=250,
        flag="flag{challenge5}",
        id=5,
        visible=False,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    6: Challenge(
        name="challenge 6",
        description="First challenge",
        tags=["easy", "intro"],
        points=100,
        flag="flag{challenge1}",
        id=1,
        visible=True,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    7: Challenge(
        name="challenge 7",
        description="Second challenge",
        tags=["medium"],
        points=200,
        flag="flag{challenge2}",
        id=2,
        visible=False,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    8: Challenge(
        name="challenge 8",
        description="Third challenge",
        tags=["hard"],
        points=300,
        flag="flag{challenge3}",
        id=3,
        visible=True,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    9: Challenge(
        name="challenge 9",
        description="Fourth challenge",
        tags=["easy", "fun"],
        points=150,
        flag="flag{challenge4}",
        id=4,
        visible=True,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
    10: Challenge(
        name="challenge 10",
        description="Fifth challenge",
        tags=["medium", "puzzle"],
        points=250,
        flag="flag{challenge5}",
        id=5,
        visible=False,
        created_at=datetime.now(UTC),
        updated_at=None,
    ),
}
_id_counter = itertools.count(1)


class ChallengeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.logger = logging.getLogger("uvicorn")

    async def with_challenge(self, id: int):
        async for db in self.db:
            chal = await db.get(ChallengeDB, id)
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
        # TODO => Missing an admin or challenge designer check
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
        return Challenge.model_validate(await self.with_challenge(id=cid))
        # TODO => Missing an admin check if challenge is not visible
        # ^ above check could be delegated to with_challenge

    async def update_challenge(self, cid: int, payload: ChallengeUpdate) -> Challenge | None:
        # TODO => Missing an admin or challenge owner check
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
        # TODO => Missing an admin or challenge owner check
        chal = await self.with_challenge(id=cid)
        async for db in self.db:
            await db.delete(chal)
            await db.flush()
            await db.commit()
        return True
