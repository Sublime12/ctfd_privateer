from fastapi import APIRouter, Depends, Header, HTTPException, status

from api.challenges import challenge_service
from api.challenges.challenge_datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)

router = APIRouter(prefix="/challenges")


# Temporary while we don't have real auth
def is_admin(x_admin: str | None = Header(None)) -> bool:
    # Simple admin check via X-Admin header. Value 'true' (case-insensitive) grants admin
    return str(x_admin).lower() == "true"


@router.get("/", response_model=list[Challenge])
def list_challenges(include_hidden: bool = False, admin: bool = Depends(is_admin)):
    if include_hidden and not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )
    return challenge_service.list_challenges(include_hidden=include_hidden or admin)


@router.post("/", response_model=Challenge, status_code=status.HTTP_201_CREATED)
def create_challenge(payload: ChallengeCreate, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    return challenge_service.create_challenge(payload)


@router.get("/{cid}", response_model=Challenge)
def get_challenge(cid: int, admin: bool = Depends(is_admin)):
    c = challenge_service.get_challenge(cid)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=Challenge)
def update_challenge(cid: int, payload: ChallengeUpdate, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    updated = challenge_service.update_challenge(cid, payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_challenge(cid: int, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    ok = challenge_service.delete_challenge(cid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@router.patch("/{cid}/visibility", response_model=Challenge)
def set_visibility(cid: int, visible: bool, admin: bool = Depends(is_admin)):
    if not admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    updated = challenge_service.update_challenge(cid, ChallengeUpdate(visible=visible))
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated
