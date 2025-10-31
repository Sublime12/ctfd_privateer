from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from dependencies import get_db
from models import (
    challenges_http,
    challenges_sql,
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


@router.get("/", response_model=list[challenges_http.Challenge])
def list_challenges(
    db: DBSession, include_hidden: bool = False, admin: bool = Depends(is_admin)
) -> list[challenges_sql.Challenge]:
    """returns the list of challenges. Supports a query param
    to get hidden challenges too"""
    if include_hidden and not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )

    statement = select(challenges_sql.Challenge)
    if include_hidden:
        statement = statement.where(challenges_sql.Challenge.visible)
    chals = db.execute(statement).scalars().all()
    return chals


@router.post("/", response_model=challenges_http.Challenge, status_code=status.HTTP_201_CREATED)
def create_challenge(
    db: DBSession, payload: challenges_http.ChallengeCreate, admin: bool = Depends(is_admin)
) -> challenges_sql.Challenge | None:
    """POST endpoint to create a challenge"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    chal = challenges_sql.Challenge(**payload.model_dump())
    db.add(chal)
    db.commit()
    db.refresh(chal)
    return chal


@router.get("/{cid}", response_model=challenges_http.Challenge)
def get_challenge(db: DBSession, cid: int, admin: bool = Depends(is_admin)):
    """GET returns an instance of a challenge by its ID"""
    c = db.get(challenges_sql.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=challenges_http.Challenge)
def update_challenge(
    db: DBSession,
    cid: int,
    payload: challenges_http.ChallengeUpdate,
    admin: bool = Depends(is_admin),
) -> challenges_sql.Challenge | None:
    """PUT update a challenge"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    c = db.get(challenges_sql.Challenge, cid)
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
    c = db.get(challenges_sql.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    db.delete(c)
    db.commit()


@router.patch("/{cid}/visibility", response_model=challenges_http.Challenge)
def set_visibility(db: DBSession, cid: int, visible: bool, admin: bool = Depends(is_admin)):
    """PATCH update the visibility flag"""
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    c = db.get(challenges_sql.Challenge, cid)
    if c is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    c.visible = visible
    db.commit()
    db.refresh(c)
    return c
