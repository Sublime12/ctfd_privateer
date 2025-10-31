from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, status

from challenges.challenge_schemas import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)
from database import SessionLocal
from sqlalchemy.orm import  Session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


router = APIRouter(prefix="/api/challenges")


# Temporary while we don't have real auth
def is_admin(x_admin: str | None = Header(None)) -> bool:
    # Simple admin check via X-Admin header. Value 'true' (case-insensitive) grants admin
    return str(x_admin).lower() == "true"


@router.get("", response_model=list[Challenge])
def list_challenges(db: Session = Depends(get_db), include_hidden: bool = False, admin: bool = Depends(is_admin)):
    if include_hidden and not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )

    statement = select(Challenge)
    if include_hidden:
        statement = statement.where(Challenge.visible)
    chals = db.execute(statement).scalars().all()
    return chals

@router.post("", response_model=Challenge, status_code=status.HTTP_201_CREATED)
def create_challenge(payload: ChallengeCreate, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    return  None


@router.get("/{cid}", response_model=Challenge)
def get_challenge(cid: int, db: Session = Depends(get_db), admin: bool = Depends(is_admin)):
    c = db.execute(select(Challenge).where(Challenge.id == cid)).scalars().first()
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=Challenge)
def update_challenge(cid: int, payload: ChallengeUpdate, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    updated = True 
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_challenge(cid: int, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    ok = True 
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@router.patch("/{cid}/visibility", response_model=Challenge)
def set_visibility(cid: int, visible: bool, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    updated =  True
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated
