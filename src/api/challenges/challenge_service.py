import itertools
from datetime import UTC, datetime

from api.challenges.challenge_datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)

_store: dict[int, Challenge] = {}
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
