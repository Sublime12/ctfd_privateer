from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.dependencies import web_session
from auth.models.user import User
from challenge.models.challenge import Challenge
from challenge.service import ChallengeService, get_challenge_service
from core.db import get_session
from core.discord import send_discord_message
from submission.datamodels import SubmissionRequest, SubmissionStatus
from submission.service import SubmissionService


async def get_submission_service(
    session: AsyncSession = Depends(get_session),
    chal_service: ChallengeService = Depends(get_challenge_service),
):
    return SubmissionService(session, chal_service)


router = APIRouter(
    prefix="/submissions",
)


@router.get("/{challenge_id}")
async def get_challenge_status(
    challenge_id: int,
    session: dict = Depends(web_session),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionStatus | None:
    user_id = session.get("uid")
    if not user_id:
        deny()

    status = await service.get_latest_with_limits(challenge_id=challenge_id, user_id=user_id)
    return status


@router.post("/{challenge_id}")
async def check_flag_submission(
    challenge_id: int,
    submission_request: SubmissionRequest,
    session: dict = Depends(web_session),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionStatus:
    user_id = session.get("uid")
    if not user_id:
        deny()

    username = session.get("username") or "anonyme"

    existing = await service.get_latest_with_limits(challenge_id=challenge_id, user_id=user_id)
    if existing is not None and existing.is_valid:
        return existing

    await service.create(
        challenge_id=challenge_id,
        user_id=user_id,
        flag=submission_request.flag,
        has_succeeded=None,
        username=username,
    )

    status = await service.get_latest_with_limits(challenge_id=challenge_id, user_id=user_id)
    assert status is not None

    if status.is_valid:
        solve_number = await service.get_solve_count(challenge_id)

        assert status.challenge_id is not None
        result = await service.db.execute(
            select(Challenge.name).where(Challenge.id == challenge_id)
        )
        challenge_name = result.scalar_one()

        user_result = await service.db.execute(select(User.team).where(User.id == user_id))
        team_name = user_result.scalar_one_or_none()

        display_name = f"{username} ({team_name})" if team_name else username

        if solve_number == 1:
            content = (
                f":drop_of_blood: Bravo à {display_name} pour le first blood "
                f"de {challenge_name} :drop_of_blood:"
            )
        else:
            content = f"Bravo à {display_name} pour le {solve_number}e solve de {challenge_name}"

        await send_discord_message(service.db, content)

    return status


def deny():
    raise HTTPException(status_code=401, detail="Not authenticated")
