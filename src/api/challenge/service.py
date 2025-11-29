import logging
import os
import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, HTTPException, UploadFile
from sqlalchemy import delete, insert, select

from challenge.models import Challenge as ChallengeDB
from challenge.models import ChallengeFile
from core.db import get_session
from orchestration.models.build import Build
from orchestration.models.orchestration import Orchestration
from notifications.broadcaster import manager as notifications_manager

from .datamodels import (
    Challenge,
    ChallengeCreate,
    ChallengeUpdate,
)

DEFAULT_UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads" / "challenges"
UPLOAD_DIR = Path(os.getenv("CHALLENGE_UPLOAD_PATH", str(DEFAULT_UPLOAD_DIR)))


async def get_challenge_service(session=Depends(get_session)):
    service = ChallengeService(session)
    return service


class ChallengeService:
    def __init__(self, db):
        self.db = db
        self.logger = logging.getLogger("uvicorn")

    async def with_challenge(self, id: int):
        chal = await self.db.get(ChallengeDB, id)
        if chal is None:
            raise HTTPException(status_code=404, detail="Challenge not found")
        return chal

    async def list_challenges(
        self, include_hidden: bool = False, considered_admin: bool = False
    ) -> list[Challenge]:
        query = select(ChallengeDB)
        if not include_hidden:
            query = query.where(ChallengeDB.visible).order_by(ChallengeDB.id)
        results = await self.db.execute(query)
        return [
            Challenge.model_validate(c, context={"considered_admin": considered_admin})
            for c in results.scalars()
        ]

    async def create_challenge(
        self, payload: ChallengeCreate, considered_admin: bool = False
    ) -> Challenge | None:
        result = await self.db.execute(
            insert(ChallengeDB)
            .values(
                name=payload.name,
                description=payload.description,
                tags=payload.tags,
                points=payload.points,
                flag=payload.flag,
                visible=True,
                max_submissions=getattr(payload, "max_submissions", 0),
            )
            .returning(ChallengeDB)
        )

        await self.db.commit()
        created = Challenge.model_validate(result.scalars().one())
        try:
            await notifications_manager.broadcast(
                {
                    "type": "challenge_created",
                    "challenge_id": created.id,
                    "name": created.name,
                    "visible": bool(created.visible),
                }
            )
        except Exception as exc:
            self.logger.exception("Failed to broadcast challenge_created: %s", exc)
        return created

    async def get_challenge(self, cid: int, considered_admin: bool = False) -> Challenge | None:
        chal = await self.with_challenge(id=cid)
        return Challenge.model_validate(chal, context={"considered_admin": considered_admin})

    async def update_challenge(
        self, cid: int, payload: ChallengeUpdate, considered_admin: bool = False
    ) -> Challenge | None:
        chal = await self.with_challenge(id=cid)
        was_visible = bool(chal.visible)

        for var, value in vars(payload).items():
            if value is not None:
                print(f"chal.{var} = {value}")
            setattr(chal, var, value) if value is not None else None

        chal.updated_at = datetime.now().replace(tzinfo=None)
        # force update emit via autoflush
        await self.db.flush()
        await self.db.commit()
        chal = await self.with_challenge(id=cid)
        updated = Challenge.model_validate(chal)

        if not was_visible and bool(updated.visible):
            try:
                await notifications_manager.broadcast(
                    {
                        "type": "challenge_revealed",
                        "challenge_id": updated.id,
                        "name": updated.name,
                    }
                )
            except Exception as exc:
                self.logger.exception("Failed to broadcast challenge_revealed: %s", exc)

        return updated

    async def delete_challenge(self, cid: int) -> bool:
        orch_ids_result = await self.db.execute(
            select(Orchestration.id).where(Orchestration.challenge_id == cid)
        )
        orch_ids = [oid for (oid,) in orch_ids_result.all()]
        if orch_ids:
            await self.db.execute(delete(Build).where(Build.orchestration_id.in_(orch_ids)))

        # delete orchestrations
        await self.db.execute(delete(Orchestration).where(Orchestration.challenge_id == cid))

        chal = await self.with_challenge(id=cid)
        await self.db.delete(chal)
        await self.db.flush()
        await self.db.commit()
        return True

    @staticmethod
    def sanitize_filename(filename: str) -> str:
        basename = os.path.basename(filename or "")

        if not basename:
            basename = "file"

        safe = re.sub(r"[^A-Za-z0-9._-]", "_", basename)

        return safe[:50]

    async def upload_files(
        self,
        cid: int,
        files: list[UploadFile],
    ) -> list[ChallengeFile]:
        await self.with_challenge(id=cid)

        stored_files: list[ChallengeFile] = []

        for f in files:
            content = await f.read()
            size = len(content)

            original_name = f.filename or "file"
            safe_name = self.sanitize_filename(original_name)
            stored_name = f"{uuid4().hex}_{safe_name}"
            file_path = UPLOAD_DIR / stored_name

            file_path.write_bytes(content)

            db_file = ChallengeFile(
                challenge_id=cid,
                filename=stored_name,
                original_name=original_name,
                content_type=f.content_type,
                size=size,
            )

            self.db.add(db_file)
            stored_files.append(db_file)

        await self.db.flush()
        await self.db.commit()

        return stored_files

    async def list_files(self, cid: int) -> list[ChallengeFile]:
        result = await self.db.execute(
            select(ChallengeFile).where(ChallengeFile.challenge_id == cid)
        )
        return list(result.scalars().all())

    async def delete_file(self, fid: int) -> bool:
        result = await self.db.execute(select(ChallengeFile).where(ChallengeFile.id == fid))
        f = result.scalar_one_or_none()

        if not f:
            return False

        file_path = UPLOAD_DIR / f.filename

        await self.db.delete(f)
        await self.db.flush()
        await self.db.commit()

        try:
            if file_path.exists():
                file_path.unlink()
        except OSError:
            self.logger.warning("Unable to delete file %s from filesystem", file_path)

        return True
