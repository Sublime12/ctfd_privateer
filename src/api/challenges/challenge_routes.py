from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.challenges import challenge_datamodels
from dependencies import get_db
from api.challenges import (
    challenge_models,
)

router = APIRouter(
    tags=["challenges"],
)

DBSession = Annotated[Session, Depends(get_db)]


# Temporary while we don't have real auth
def is_admin(x_admin: str | None = Header(None)) -> bool:
    """a quick check for admin rights because they have more"""
    # Simple admin check via X-Admin header.
    # Value 'true' (case-insensitive) grants admin
    return str(x_admin).lower() == "true"


@router.get("/", response_model=list[challenge_datamodels.Challenge])
def list_challenges(
    db: DBSession, include_hidden: bool = False, admin: bool = Depends(is_admin)
) -> list[challenge_models.Challenge]:
    """returns the list of challenges. Supports a query param
    to get hidden challenges too"""
    if include_hidden and not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )

    statement = select(challenge_models.Challenge)
    if include_hidden:
        statement = statement.where(challenge_models.Challenge.visible)
    chals = db.execute(statement).scalars().all()
    return chals


@router.post("/", response_model=challenge_datamodels.Challenge, status_code=status.HTTP_201_CREATED)
def create_challenge(
    db: DBSession, payload: challenge_datamodels.ChallengeCreate, admin: bool = Depends(is_admin)
) -> challenge_models.Challenge | None:
    """POST endpoint to create a challenge"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    chal = challenge_models.Challenge(**payload.model_dump())
    db.add(chal)
    db.commit()
    db.refresh(chal)
    return chal


@router.get("/{cid}", response_model=challenge_datamodels.Challenge)
def get_challenge(db: DBSession, cid: int, admin: bool = Depends(is_admin)):
    """GET returns an instance of a challenge by its ID"""
    c = db.get(challenge_models.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=challenge_datamodels.Challenge)
def update_challenge(
    db: DBSession,
    cid: int,
    payload: challenge_datamodels.ChallengeUpdate,
    admin: bool = Depends(is_admin),
) -> challenge_models.Challenge | None:
    """PUT update a challenge"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    c = db.get(challenge_models.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    for key, val in payload.model_dump(exclude_none=True).items():
        setattr(c, key, val)

    db.commit()
    db.refresh(c)
    return c


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_challenge(db: DBSession, cid: int, admin: bool = Depends(is_admin)):
    """DELETE removes a challenge by its ID"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    c = db.get(challenge_models.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    db.delete(c)
    db.commit()


@router.patch("/{cid}/visibility", response_model=challenge_datamodels.Challenge)
def set_visibility(db: DBSession, cid: int, visible: bool, admin: bool = Depends(is_admin)):
    """PATCH update the visibility flag"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    c = db.get(challenge_models.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    c.visible = visible
    db.commit()
    db.refresh(c)
    return c
