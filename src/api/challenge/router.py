from fastapi import APIRouter, Depends, Header, HTTPException, status

from auth.acl import Action
from auth.decorators import with_acl
from auth.dependencies import authorize, get_user_role, web_session
from core.db import get_session

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)
from .service import ChallengeService


def get_challenge_service(session=Depends(get_session)):
    return ChallengeService(get_session())


ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}

router = APIRouter(
    prefix="/challenges",
    dependencies=[
        Depends(get_challenge_service),
        Depends(get_user_role),
        Depends(web_session),
        Depends(authorize),
    ],
)

ADMIN_EQUIVALENT_ROLES = ['sa', 'admin']


@router.get("/", response_model=list[Challenge])
@with_acl(ACL)
async def list_challenges(include_hidden: bool = False):
    considered_admin = get_user_role() in ADMIN_EQUIVALENT_ROLES
    if include_hidden and not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )
    return await get_challenge_service().list_challenges(include_hidden=include_hidden or considered_admin)


@router.post("/", response_model=Challenge, status_code=status.HTTP_201_CREATED)
@with_acl(ACL)
async def create_challenge(payload: ChallengeCreate):
    return await get_challenge_service().create_challenge(payload=payload)


@router.get("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def get_challenge(cid: int):
    c = await get_challenge_service().get_challenge(cid=cid)
    r = get_user_role()
    print(f"user role found is {r}")
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    considered_admin = r in ADMIN_EQUIVALENT_ROLES
    if not c.visible and not considered_admin:
        print(f"FAWK, {considered_admin}, {ADMIN_EQUIVALENT_ROLES}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return c


@router.put("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def update_challenge(cid: int, payload: ChallengeUpdate):
    updated = await get_challenge_service().update_challenge(cid=cid, payload=payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
@with_acl(ACL)
async def delete_challenge(cid: int):
    ok = await get_challenge_service().delete_challenge(cid=cid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@router.patch("/{cid}/visibility", response_model=Challenge)
@with_acl(ACL)
async def set_visibility(cid: int, visible: bool):
    updated = await get_challenge_service().update_challenge(
        cid=cid, payload=ChallengeUpdate(visible=visible)
    )
    return updated
