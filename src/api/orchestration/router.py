import random
import re
import shutil
import string
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import docker
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from auth.models.user import User
from auth.router import require_user
from challenge.models.challenge import Challenge
from core.db import get_session
from orchestration.models import Build
from orchestration.models.instance import Instance

from .models import Orchestration

router = APIRouter()
BASE_DIR = Path("/data/orchestrations")


def generate_random_string(length: int) -> str:
    characters = string.ascii_letters + string.digits
    random_string = "".join(random.choice(characters) for _ in range(length))
    return random_string


def normalize_subdomain(value: str) -> str:
    value = value.strip().lower()
    if not value:
        raise HTTPException(status_code=400, detail="Hostname est requis")

    max_value = 63
    if len(value) > max_value:
        raise HTTPException(status_code=400, detail="Hostname trop long")

    if not re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?", value):
        raise HTTPException(
            status_code=400,
            detail="Le hostname doit être valide dans un url.",
        )

    return value


def validate_internal_port(port: int) -> int:
    max_port = 65535
    if port <= 0 or port > max_port:
        raise HTTPException(status_code=400, detail="Invalid internal port")
    return port


def validate_mode(mode: str) -> str:
    if mode not in ("global", "per_user"):
        raise HTTPException(status_code=400, detail="Invalid orchestration mode")
    return mode


class OrchestrationSummary(BaseModel):
    id: int
    challenge_id: int
    challenge_name: str
    builds_count: int
    active_build_status: str | None
    mode: str
    global_instance_id: int | None
    global_instance_host: str | None


@router.get(
    "/orchestrations/summary",
    response_model=list[OrchestrationSummary],
)
async def get_orchestration_summary(
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
    builds_count_subq = (
        select(func.count(Build.id))
        .where(Build.orchestration_id == Orchestration.id)
        .correlate(Orchestration)
        .scalar_subquery()
    )

    ActiveBuild = aliased(Build)

    global_instance_id_subq = (
        select(Instance.id)
        .join(Build, Instance.build_id == Build.id)
        .where(
            Build.orchestration_id == Orchestration.id,
            Instance.status == "running",
        )
        .order_by(Instance.created_at.desc())
        .limit(1)
        .scalar_subquery()
    )

    global_instance_host_subq = (
        select(Instance.host)
        .join(Build, Instance.build_id == Build.id)
        .where(
            Build.orchestration_id == Orchestration.id,
            Instance.status == "running",
        )
        .order_by(Instance.created_at.desc())
        .limit(1)
        .scalar_subquery()
    )

    user_instance_id_subq = (
        select(Instance.id)
        .join(Build, Instance.build_id == Build.id)
        .where(
            Build.orchestration_id == Orchestration.id,
            Instance.status == "running",
            Instance.user_id == user_id,
        )
        .order_by(Instance.created_at.desc())
        .limit(1)
        .scalar_subquery()
    )

    user_instance_host_subq = (
        select(Instance.host)
        .join(Build, Instance.build_id == Build.id)
        .where(
            Build.orchestration_id == Orchestration.id,
            Instance.status == "running",
            Instance.user_id == user_id,
        )
        .order_by(Instance.created_at.desc())
        .limit(1)
        .scalar_subquery()
    )

    stmt = (
        select(
            Orchestration.id,
            Orchestration.challenge_id,
            Challenge.name.label("challenge_name"),
            builds_count_subq.label("builds_count"),
            ActiveBuild.status.label("active_build_status"),
            Orchestration.spec,
            global_instance_id_subq.label("global_instance_id"),
            global_instance_host_subq.label("global_instance_host"),
            user_instance_id_subq.label("user_instance_id"),
            user_instance_host_subq.label("user_instance_host"),
        )
        .join(Challenge, Challenge.id == Orchestration.challenge_id)
        .outerjoin(ActiveBuild, ActiveBuild.id == Orchestration.active_build_id)
    )

    result = await db.execute(stmt)
    rows = result.all()

    summaries: list[OrchestrationSummary] = []
    for row in rows:
        spec = row.spec or {}
        mode = spec.get("mode", "per_user")

        if mode == "global":
            instance_id = row.global_instance_id
            instance_host = row.global_instance_host
        else:
            instance_id = row.user_instance_id
            instance_host = row.user_instance_host

        summaries.append(
            OrchestrationSummary(
                id=row.id,
                challenge_id=row.challenge_id,
                challenge_name=row.challenge_name,
                builds_count=row.builds_count or 0,
                active_build_status=row.active_build_status,
                mode=mode,
                global_instance_id=instance_id,
                global_instance_host=instance_host,
            )
        )

    return summaries

