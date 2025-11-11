from fastapi import APIRouter, Depends, Header, HTTPException, status

from auth.acl import Action
from auth.decorators import with_acl
from auth.dependencies import authorize
from core.db import get_session

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)
from .service import ChallengeService


def get_challenge_service(session=Depends(get_session)):
    return ChallengeService(get_session())


ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE]}

router = APIRouter(
    prefix="/challenges",
    dependencies=[Depends(get_challenge_service), Depends(authorize)],
)


# Temporary while we don't have real auth
def is_admin(x_admin: str | None = Header(None)) -> bool:
    # Simple admin check via X-Admin header. Value 'true' (case-insensitive) grants admin
    return str(x_admin).lower() == "true"


@router.get("/", response_model=list[Challenge])
@with_acl(ACL)
async def list_challenges(include_hidden: bool = False, admin: bool = Depends(is_admin)):
    if include_hidden and not admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )
    return await get_challenge_service().list_challenges(include_hidden=include_hidden or admin)


@router.post("/", response_model=Challenge, status_code=status.HTTP_201_CREATED)
@with_acl(ACL)
async def create_challenge(payload: ChallengeCreate, admin: bool = Depends(is_admin)):
    return await get_challenge_service().create_challenge(payload=payload)


@router.get("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def get_challenge(cid: int, admin: bool = Depends(is_admin)):
    c = await get_challenge_service().get_challenge(cid=cid)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def update_challenge(cid: int, payload: ChallengeUpdate, admin: bool = Depends(is_admin)):
    updated = await get_challenge_service().update_challenge(cid=cid, payload=payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
@with_acl(ACL)
async def delete_challenge(cid: int, admin: bool = Depends(is_admin)):
    ok = await get_challenge_service().delete_challenge(cid=cid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@router.patch("/{cid}/visibility", response_model=Challenge)
@with_acl(ACL)
async def set_visibility(cid: int, visible: bool, admin: bool = Depends(is_admin)):
    updated = await get_challenge_service().update_challenge(
        cid=cid, payload=ChallengeUpdate(visible=visible)
    )
    return updated
