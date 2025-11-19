import random
import shutil
import string
import tempfile
from datetime import datetime
from pathlib import Path

import docker
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.router import require_user
from core.db import get_session
from orchestration.models import Build
from orchestration.models.instance import Instance

from .models import Orchestration

router = APIRouter()
BASE_DIR = Path("/data/orchestrations")


def generate_random_string(length):
    characters = string.ascii_letters + string.digits
    random_string = "".join(random.choice(characters) for _ in range(length))
    return random_string


@router.post(
    "/orchestrations/{challenge_id}",
    status_code=status.HTTP_201_CREATED,
)
async def configure_orchestration(
    challenge_id: int,
    internal_port: int,
    bundle: UploadFile = File(...),
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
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
    db, challenge_id: int, user_id: int, internal_port: int, bundle_path: str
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
        )
        db.add(orchestration)
        await db.flush()
    else:
        orchestration.internal_port = internal_port
        orchestration.bundle_path = bundle_path

    build = Build(
        orchestration_id=orchestration.id,
        status="pending",
    )
    db.add(build)
    await db.flush()
    return build, orchestration


docker_client = docker.from_env()


@router.post(
    "/instances/{challenge_id}",
    status_code=status.HTTP_201_CREATED,
)
async def start_instance(
    challenge_id: int,
    db: AsyncSession = Depends(get_session),
    user_id: int = Depends(require_user),
):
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
                return {"id": existing_instance.id, "url": f"https://{existing_instance.host}/"}
        except Exception:
            existing_instance.status = "stopped"
            await db.commit()

    host = f"user{user_id}-ch{challenge_id}.chals.privateer.localhost"

    instance = start_instance_from_build(build, user_id=user_id, host=host)

    db.add(instance)
    await db.commit()
    await db.refresh(instance)

    return {"id": instance.id, "url": f"https://{instance.host}/"}


def run_build(build: Build, orchestration: Orchestration, context_dir: str) -> None:
    tag = f"orchestr_{orchestration.id}_build_{build.id}:v1"
    _, logs = docker_client.images.build(
        path=str(Path(context_dir)),
        dockerfile="Dockerfile",
        tag=tag,
        rm=True,
    )
    output_lines = []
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

    container = docker_client.containers.run(
        image=build.image_tag,
        detach=True,
        environment={},
        network="web",
        labels=labels,
        name=f"inst_{build.id}_{user_id}",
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
