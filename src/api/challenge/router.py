from contextlib import suppress

from fastapi import APIRouter, Depends, HTTPException, status

from auth.acl import Action
from auth.decorators import with_acl
from auth.dependencies import authorize, get_user_role, web_session

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)
from .service import ChallengeService, get_challenge_service

ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}

router = APIRouter(
    prefix="/challenges",
    dependencies=[
        Depends(get_challenge_service),
        Depends(web_session),
        Depends(authorize),
    ],
)

ADMIN_EQUIVALENT_ROLES = ["sa", "admin"]


@router.get("/", response_model=list[Challenge])
@with_acl(ACL)
async def list_challenges(
    include_hidden: bool = False,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if include_hidden and not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may include hidden challenges",
        )
    challenges = await service.list_challenges(include_hidden=include_hidden or considered_admin)
    if not considered_admin:
        for c in challenges:
            with suppress(Exception):
                c.flag = None
    return challenges


@router.post("/", response_model=Challenge, status_code=status.HTTP_201_CREATED)
@with_acl(ACL)
async def create_challenge(
    payload: ChallengeCreate,
    service: ChallengeService = Depends(get_challenge_service),
):
    return await service.create_challenge(payload=payload)


@router.get("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def get_challenge(
    cid: int,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    c = await service.get_challenge(cid=cid)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if not c.visible and not considered_admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not considered_admin:
        with suppress(Exception):
            c.flag = None
    return c


@router.put("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def update_challenge(
    cid: int,
    payload: ChallengeUpdate,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may update challenges",
        )

    updated = await service.update_challenge(cid=cid, payload=payload)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    print(updated.updated_at)
    return updated


@router.delete("/{cid}", status_code=status.HTTP_204_NO_CONTENT)
@with_acl(ACL)
async def delete_challenge(
    cid: int,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may delete challenges",
        )

    ok = await service.delete_challenge(cid=cid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)


@router.patch("/{cid}/visibility", response_model=Challenge)
@with_acl(ACL)
async def set_visibility(
    cid: int,
    visible: bool,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may change visibility",
        )

    updated = await service.update_challenge(cid=cid, payload=ChallengeUpdate(visible=visible))
    return updated
