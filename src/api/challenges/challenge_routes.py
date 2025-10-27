
from typing import Dict, List, Optional

from datetime import datetime
from fastapi import APIRouter, Depends, Header, HTTPException, status

from ..models.challenge import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)


router = APIRouter(prefix="/challenges")

# Temporary while we don't have real auth
def is_admin(x_admin: str | None = Header(None)) -> bool:
    # Simple admin check via X-Admin header. Value 'true' (case-insensitive) grants admin
    return str(x_admin).lower() == "true"


# Temporary: in-memory db
_store: Dict[int, Challenge] = {}
_next_id = 1


def _list(include_hidden: bool = False) -> List[Challenge]:
    items = list(_store.values())
    if not include_hidden:
        items = [c for c in items if c.visible]
    return items


def _create(payload: ChallengeCreate) -> Challenge:
    global _next_id
    cid = _next_id
    _next_id += 1
    now = datetime.utcnow()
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


def _get(cid: int) -> Optional[Challenge]:
    return _store.get(cid)


def _update(cid: int, payload: ChallengeUpdate) -> Optional[Challenge]:
    existing = _store.get(cid)
    if not existing:
        return None
    data = existing.dict()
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
    data["updated_at"] = datetime.utcnow()
    updated = Challenge(**data)
    _store[cid] = updated
    return updated


def _delete(cid: int) -> bool:
    return _store.pop(cid, None) is not None


@router.get("/", response_model=List[Challenge])
def list_challenges(include_hidden: bool = False, admin: bool = Depends(is_admin)):
    if include_hidden and not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )
    return _list(include_hidden=include_hidden or admin)


@router.post("/", response_model=Challenge, status_code=status.HTTP_201_CREATED)
def create_challenge(payload: ChallengeCreate, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    return _create(payload)


@router.get("/{cid}", response_model=Challenge)
def get_challenge(cid: int, admin: bool = Depends(is_admin)):
    c = _get(cid)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=Challenge)
def update_challenge(cid: int, payload: ChallengeUpdate, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    updated = _update(cid, payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_challenge(cid: int, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    ok = _delete(cid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return None


@router.patch("/{cid}/visibility", response_model=Challenge)
def set_visibility(cid: int, visible: bool, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    updated = _update(cid, ChallengeUpdate(visible=visible))
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated
