import itertools
from datetime import UTC, datetime

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)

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


def list_challenges(include_hidden: bool = False) -> list[Challenge]:
    items = list(_store.values())
    if not include_hidden:
        items = [c for c in items if c.visible]
    return items


def create_challenge(payload: ChallengeCreate) -> Challenge:
    cid = next(_id_counter)
    now = datetime.now(UTC)
    challenge = Challenge(
        id=cid,
        title=payload.title,
        description=payload.description,
        tags=payload.tags,
        points=payload.points,
        flag=payload.flag,
        visible=True,
        created_at=now,
        updated_at=None,
    )
    _store[cid] = challenge
    return challenge


def get_challenge(cid: int) -> Challenge | None:
    return _store.get(cid)


def update_challenge(cid: int, payload: ChallengeUpdate) -> Challenge | None:
    existing = _store.get(cid)
    if not existing:
        return None
    data = existing.model_dump()
    if payload.title is not None:
        data["title"] = payload.title
    if payload.description is not None:
        data["description"] = payload.description
    if payload.tags is not None:
        data["tags"] = payload.tags
    if payload.points is not None:
        data["points"] = payload.points
    if payload.flag is not None:
        data["flag"] = payload.flag
    if payload.visible is not None:
        data["visible"] = payload.visible
    data["updated_at"] = datetime.now(UTC)
    updated = Challenge(**data)
    _store[cid] = updated
    return updated


def delete_challenge(cid: int) -> bool:
    return _store.pop(cid, None) is not None
