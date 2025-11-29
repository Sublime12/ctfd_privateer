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



@router.post(
    "/orchestrations/{challenge_id}",
    status_code=status.HTTP_201_CREATED,
)
async def configure_orchestration(
    challenge_id: int,
    internal_port: int = Form(...),
    hostname_base: str = Form(...),
    mode: str = Form("per_user"),
    bundle: UploadFile = File(...),
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
    internal_port = validate_internal_port(internal_port)
    hostname_base = normalize_subdomain(hostname_base)
    mode = validate_mode(mode)

    await assert_hostname_unique(db, hostname_base, challenge_id)

    if bundle.filename is None:
        raise HTTPException(status_code=400, detail="Invalid file name")

    challenge_dir = BASE_DIR / str(challenge_id)
    build_dir = challenge_dir / "build"
    challenge_dir.mkdir(parents=True, exist_ok=True)
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)

    tmp_dir = Path(tempfile.mkdtemp())
    bundle_path = tmp_dir / bundle.filename
    with bundle_path.open("wb") as f:
        shutil.copyfileobj(bundle.file, f)

    shutil.unpack_archive(str(bundle_path), str(build_dir))

    dockerfile_path = build_dir / "Dockerfile"
    if not dockerfile_path.exists():
        raise HTTPException(status_code=400, detail="Dockerfile not found in bundle root")

    build, orchestration = await create_orchestration_and_build(
        db=db,
        challenge_id=challenge_id,
        user_id=user_id,
        internal_port=internal_port,
        bundle_path=str(bundle_path),
        hostname_base=hostname_base,
        mode=mode,
    )

    try:
        run_build(build, orchestration, context_dir=str(build_dir))
    except Exception as e:
        build.status = "failed"
        build.logs = str(e)
        await db.commit()
        raise HTTPException(status_code=400, detail="Docker build failed") from e

    await db.commit()
    await db.refresh(orchestration)
    await db.refresh(build)

    return {
        "orchestration_id": orchestration.id,
        "build_id": build.id,
        "status": build.status,
        "image_tag": build.image_tag,
    }


async def create_orchestration_and_build(
    db: AsyncSession,
    challenge_id: int,
    user_id: int,
    internal_port: int,
    bundle_path: str,
    hostname_base: str,
    mode: str,
) -> tuple[Build, Orchestration]:
    orchestration = await db.scalar(
        select(Orchestration).where(Orchestration.challenge_id == challenge_id)
    )
    if orchestration is None:
        orchestration = Orchestration(
            challenge_id=challenge_id,
            internal_port=internal_port,
            bundle_path=bundle_path,
            created_by_user_id=user_id,
            spec={"hostname_base": hostname_base, "mode": mode},
        )
        db.add(orchestration)
        await db.flush()
    else:
        orchestration.internal_port = internal_port
        orchestration.bundle_path = bundle_path
        spec = orchestration.spec or {}
        spec["hostname_base"] = hostname_base
        spec["mode"] = mode
        orchestration.spec = spec

    build = Build(
        orchestration_id=orchestration.id,
        status="pending",
    )
    db.add(build)
    await db.flush()
    return build, orchestration


def get_docker_client():
    return docker.from_env()


SUBDOMAIN_SUFFIX = "chals.privateer.localhost"


async def assert_hostname_unique(
    db: AsyncSession,
    hostname_base: str,
    challenge_id: int,
) -> None:
    stmt = select(Orchestration).where(Orchestration.challenge_id != challenge_id)
    result = await db.execute(stmt)
    rows = result.scalars().all()

    for orch in rows:
        spec = orch.spec or {}
        if spec.get("hostname_base") == hostname_base:
            raise HTTPException(
                status_code=400,
                detail="Ce hostname est déjà utilisé par un autre challenge",
            )


@router.post(
    "/instances/{challenge_id}",
    status_code=status.HTTP_201_CREATED,
)
async def start_instance(
    challenge_id: int,
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
    docker_client = get_docker_client()
    orchestration = await db.scalar(
        select(Orchestration).where(Orchestration.challenge_id == challenge_id)
    )
    if orchestration is None:
        raise HTTPException(status_code=404, detail="No orchestration for this challenge")

    if orchestration.active_build_id is None:
        raise HTTPException(status_code=400, detail="No active build for this orchestration")

    build = await db.get(Build, orchestration.active_build_id)
    if build is None or build.status != "success":
        raise HTTPException(status_code=400, detail="Active build is not usable")

    spec = orchestration.spec or {}
    base = spec.get("hostname_base")
    if not base:
        raise HTTPException(status_code=400, detail="Orchestration hostname is not configured")

    base = normalize_subdomain(base)
    mode = spec.get("mode", "per_user")

    if mode == "global":
        existing_instance = await db.scalar(
            select(Instance).where(
                Instance.build_id == build.id,
                Instance.status == "running",
            )
        )
    else:
        existing_instance = await db.scalar(
            select(Instance).where(
                Instance.build_id == build.id,
                Instance.user_id == user_id,
                Instance.status == "running",
            )
        )

    if existing_instance is not None and existing_instance.container_id:
        try:
            container = docker_client.containers.get(existing_instance.container_id)
            container.reload()
            if container.status in ("running", "restarting"):
                return {
                    "id": existing_instance.id,
                    "challenge_id": challenge_id,
                    "build_id": build.id,
                    "host": existing_instance.host,
                    "url": f"https://{existing_instance.host}/",
                }
        except Exception:
            existing_instance.status = "stopped"
            await db.commit()

    label = f"{base}" if mode == "global" else f"{base}-u{user_id}"

    MAX = 63
    if len(label) > MAX:
        raise HTTPException(status_code=400, detail="Resulting hostname is too long")

    host = f"{label}.{SUBDOMAIN_SUFFIX}"

    try:
        instance = start_instance_from_build(build, user_id=user_id, host=host)
    except Exception as e:
        if "already in use" in str(e):
            raise HTTPException(
                status_code=409,
                detail="An instance container with this name already exists."
                + "Try stopping it first.",
            ) from e
        raise HTTPException(status_code=500, detail="Docker start failed") from e

    db.add(instance)
    await db.commit()
    await db.refresh(instance)

    return {
        "id": instance.id,
        "challenge_id": challenge_id,
        "build_id": build.id,
        "host": instance.host,
        "url": f"https://{instance.host}/",
    }


def run_build(build: Build, orchestration: Orchestration, context_dir: str) -> None:
    docker_client = get_docker_client()
    tag = f"orchestr_{orchestration.id}_build_{build.id}:v1"
    _, logs = docker_client.images.build(
        path=str(Path(context_dir)),
        dockerfile="Dockerfile",
        tag=tag,
        rm=True,
    )
    output_lines: list[str] = []
    for chunk in logs:
        if isinstance(chunk, dict) and "stream" in chunk:
            output_lines.append(chunk["stream"])
        elif isinstance(chunk, dict) and "error" in chunk:
            output_lines.append(chunk["error"])
    build.image_tag = tag
    build.logs = "".join(output_lines)
    build.status = "success"
    build.finished_at = datetime.now()
    orchestration.active_build_id = build.id


def start_instance_from_build(build: Build, user_id: int, host: str) -> Instance:
    if build.image_tag is None:
        raise ValueError("build.image_tag is not set so build is not usable")

    orchestration = build.orchestration
    router_name = host.replace(".", "_")
    random_suffix = generate_random_string(6)
    container_name = f"inst_{build.id}_{user_id}_{random_suffix}"

    labels = {
        "traefik.enable": "true",
        f"traefik.http.routers.{router_name}.rule": f"Host(`{host}`)",
        f"traefik.http.routers.{router_name}.entrypoints": "websecure",
        f"traefik.http.routers.{router_name}.tls": "true",
        "traefik.docker.network": "web",
        f"traefik.http.services.{router_name}.loadbalancer.server.port": str(
            orchestration.internal_port
        ),
    }

    docker_client = get_docker_client()

    container = docker_client.containers.run(
        image=build.image_tag,
        detach=True,
        environment={},
        network="web",
        labels=labels,
        name=container_name,
    )

    instance = Instance(
        build_id=build.id,
        user_id=user_id,
        host=host,
        container_id=container.id,
        status="running",
    )
    return instance


@router.delete(
    "/instances/{instance_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def stop_instance(
    instance_id: int,
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
    docker_client = get_docker_client()
    instance = await db.get(Instance, instance_id)
    if instance is None or instance.user_id != user_id:
        raise HTTPException(status_code=404, detail="Instance not found")

    if instance.container_id:
        try:
            container = docker_client.containers.get(instance.container_id)
            container.stop()
            container.remove()
        except Exception:
            pass

    instance.status = "stopped"
    await db.commit()


class DashboardStats(BaseModel):
    active_instances: int
    builds_last_hour: int
    builds_last_24h: int


class RecentBuild(BaseModel):
    id: int
    challenge_name: str
    status: str
    finished_at: datetime | None


class RunningInstance(BaseModel):
    id: int
    challenge_name: str
    user_label: str
    uptime_seconds: int


class OrchestrationDashboard(BaseModel):
    stats: DashboardStats
    recent_builds: list[RecentBuild]
    running_instances: list[RunningInstance]


@router.get(
    "/orchestrations/dashboard",
    response_model=OrchestrationDashboard,
)
async def get_orchestration_dashboard(
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
    now = datetime.utcnow()
    one_hour_ago = now - timedelta(hours=1)
    day_ago = now - timedelta(hours=24)

    active_instances_count = await db.scalar(
        select(func.count(Instance.id)).where(Instance.status == "running")
    )

    builds_last_hour = await db.scalar(
        select(func.count(Build.id)).where(
            Build.finished_at.is_not(None),
            Build.finished_at >= one_hour_ago,
        )
    )

    builds_last_24h = await db.scalar(
        select(func.count(Build.id)).where(
            Build.finished_at.is_not(None),
            Build.finished_at >= day_ago,
        )
    )

    BuildChallenge = aliased(Build)
    stmt_builds = (
        select(
            BuildChallenge.id,
            Challenge.name.label("challenge_name"),
            BuildChallenge.status,
            BuildChallenge.finished_at,
        )
        .join(Orchestration, Orchestration.id == BuildChallenge.orchestration_id)
        .join(Challenge, Challenge.id == Orchestration.challenge_id)
        .where(BuildChallenge.finished_at.is_not(None))
        .order_by(BuildChallenge.finished_at.desc())
        .limit(10)
    )
    builds_result = await db.execute(stmt_builds)
    build_rows = builds_result.all()

    InstanceChallenge = aliased(Instance)
    stmt_instances = (
        select(
            InstanceChallenge.id,
            Challenge.name.label("challenge_name"),
            User.username.label("user_name"),
            User.id.label("user_id"),
            InstanceChallenge.created_at,
        )
        .join(Build, Build.id == InstanceChallenge.build_id)
        .join(Orchestration, Orchestration.id == Build.orchestration_id)
        .join(Challenge, Challenge.id == Orchestration.challenge_id)
        .join(User, User.id == InstanceChallenge.user_id)
        .where(InstanceChallenge.status == "running")
        .order_by(InstanceChallenge.created_at.desc())
        .limit(10)
    )
    instances_result = await db.execute(stmt_instances)
    instance_rows = instances_result.all()

    stats = DashboardStats(
        active_instances=active_instances_count or 0,
        builds_last_hour=builds_last_hour or 0,
        builds_last_24h=builds_last_24h or 0,
    )

    recent_builds = [
        RecentBuild(
            id=row.id,
            challenge_name=row.challenge_name,
            status=row.status,
            finished_at=row.finished_at,
        )
        for row in build_rows
    ]

    running_instances: list[RunningInstance] = []
    for row in instance_rows:
        created_at = row.created_at
        if created_at is None:
            uptime_seconds = 0
        else:
            uptime_delta = now - created_at.replace(tzinfo=None)
            uptime_seconds = max(int(uptime_delta.total_seconds()), 0)
        user_label = row.user_name or f"User #{row.user_id}"
        running_instances.append(
            RunningInstance(
                id=row.id,
                challenge_name=row.challenge_name,
                user_label=user_label,
                uptime_seconds=uptime_seconds,
            )
        )

    return OrchestrationDashboard(
        stats=stats,
        recent_builds=recent_builds,
        running_instances=running_instances,
    )


@router.delete(
    "/orchestrations/{challenge_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_orchestration(
    challenge_id: int,
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
    docker_client = get_docker_client()
    orchestration = await db.scalar(
        select(Orchestration).where(Orchestration.challenge_id == challenge_id)
    )
    if orchestration is None:
        raise HTTPException(status_code=404, detail="Orchestration not found for this challenge")

    builds_result = await db.execute(
        select(Build).where(Build.orchestration_id == orchestration.id)
    )
    builds = builds_result.scalars().all()

    for build in builds:
        instances_result = await db.execute(select(Instance).where(Instance.build_id == build.id))
        instances = instances_result.scalars().all()

        for instance in instances:
            if instance.container_id:
                try:
                    container = docker_client.containers.get(instance.container_id)
                    container.stop()
                    container.remove()
                except Exception:
                    pass
            await db.delete(instance)

        await db.delete(build)

    challenge_dir = BASE_DIR / str(challenge_id)
    if challenge_dir.exists():
        shutil.rmtree(challenge_dir, ignore_errors=True)

    await db.delete(orchestration)
    await db.commit()
