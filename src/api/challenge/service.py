import itertools
from datetime import UTC, datetime

from core.db import get_session
from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)

# keeping for copying over to test DB
_store: dict[int, Challenge] = {
    1: Challenge(
        title="challenge 1",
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
        title="challenge 2",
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
        title="challenge 3",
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
        title="challenge 4",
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
        title="challenge 5",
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
        title="challenge 6",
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
        title="challenge 7",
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
        title="challenge 8",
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
        title="challenge 9",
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
        title="challenge 10",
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

async def with_challenge(id: int):
    async for session in get_session():
        result = session.execute(select(Challenge).where(Challenge.id = cid).scalars().first()
        if result is None:
            raise HTTPException(status_code=404, detail="Challenge not found")
        yield result


async def list_challenges(include_hidden: bool = False) -> list[Challenge]:
    query = select(Challenge)
    if not include_hidden:
        query = query.where(Challenge.visible = True).order_by(Challenge.id)
    async for session in get_session():
        return session.execute(query).scalars()


async def create_challenge(payload: ChallengeCreate) -> Challenge:
    # TODO => Missing an admin or challenge designer check
    async for session in get_session():
        return session.execute(
            insert(Challenge).values(
                title=payload.title,
                description=payload.description,
                tags=pauload.tags,
                points=payload.points,
                flag=payload.flag,
                visible=True
            ).returning(challenge)
        ).scalars().first()


async def get_challenge(cid: int) -> Challenge | None:
    async with chal as with_challenge(cid):
        # TODO => Missing an admin check if challenge is not visible
        # ^ above check could be delegated to with_challenge
        return chal


async def update_challenge(cid: int, payload: ChallengeUpdate) -> Challenge | None:
    # TODO => Missing an admin or challenge owner check
    async with chal as with_challenge(cid):
        for var, val in vars(payload).items():
            setattr(chal, var, val) if val else None

        chal.updated_at = datetime.now(UTC)
        session.add(chal)
        session.commit()
        session.refresh(chal)
        return chal

async def delete_challenge(cid: int) -> bool:
    # TODO => Missing an admin or challenge owner check
    async with chal as with_challenge(cid):
        session.delete(chal)
        session.commit()
        return True
