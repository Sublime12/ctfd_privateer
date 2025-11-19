from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.acl import Action
from auth.decorators import with_acl
from auth.dependencies import authorize, get_user_role, web_session
from challenge.models import Challenge as ChallengeDB
from core.db import get_session

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeFileOut,
    ChallengeUpdate,
)
from .models.challenge_file import ChallengeFile
from .service import ChallengeService, get_challenge_service

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads" / "challenges"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}

router = APIRouter(
    prefix="/challenges",
    dependencies=[
        Depends(get_challenge_service),
        Depends(web_session),
        Depends(authorize),
    ],
    tags=["challenges"],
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
    challenges = await service.list_challenges(
        include_hidden=include_hidden or considered_admin,
        considered_admin=considered_admin,
    )
    return challenges


@router.post("/", response_model=Challenge, status_code=status.HTTP_201_CREATED)
@with_acl(ACL)
async def create_challenge(
    payload: ChallengeCreate,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    return await service.create_challenge(payload=payload, considered_admin=considered_admin)


@router.get("/{cid}", response_model=Challenge)
@with_acl(ACL)
async def get_challenge(
    cid: int,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    c = await service.get_challenge(cid=cid, considered_admin=considered_admin)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not considered_admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    # Let the datamodel/service hide the flag based on validation context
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

    updated = await service.update_challenge(
        cid=cid, payload=payload, considered_admin=considered_admin
    )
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
    updated = await service.update_challenge(
        cid=cid, payload=ChallengeUpdate(visible=visible), considered_admin=considered_admin
    )
    return updated


#########


@router.post("/{cid}/files", response_model=list[ChallengeFileOut])
@with_acl(ACL)
async def upload_challenge_files(
    cid: int,
    files: list[UploadFile] = File(...),
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may upload files for challenges",
        )

    db_files = await service.upload_files(cid=cid, files=files)
    return db_files


@router.get("/{cid}/files", response_model=list[ChallengeFileOut])
@with_acl(ACL)
async def list_challenge_files(
    cid: int,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    c = await service.get_challenge(cid=cid, considered_admin=considered_admin)
    if not c:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if not c.visible and not considered_admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return await service.list_files(cid=cid)


@router.get("/files/{fid}")
@with_acl(ACL)
async def download_challenge_file(
    fid: int,
    user_role=Depends(get_user_role),
    db: AsyncSession = Depends(get_session),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES

    stmt = (
        select(ChallengeFile, ChallengeDB)
        .join(ChallengeDB, ChallengeDB.id == ChallengeFile.challenge_id)
        .where(ChallengeFile.id == fid)
    )

    result = await db.execute(stmt)
    row = result.one_or_none()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )

    f, chal = row

    if not chal.visible and not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )

    file_path = UPLOAD_DIR / f.filename
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File missing on server",
        )

    return FileResponse(
        file_path,
        filename=f.original_name,
        media_type=f.content_type or "application/octet-stream",
<<<<<<< HEAD
    )


@router.delete("/files/{fid}", status_code=status.HTTP_204_NO_CONTENT)
@with_acl(ACL)
async def delete_challenge_file(
    fid: int,
    user_role=Depends(get_user_role),
    service: ChallengeService = Depends(get_challenge_service),
):
    considered_admin = user_role in ADMIN_EQUIVALENT_ROLES
    if not considered_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins may delete challenge files",
        )

    ok = await service.delete_file(fid)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )
=======
    )
>>>>>>> 2d35aea (feat(upload): add full challenge file upload support via API)
