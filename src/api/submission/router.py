from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from submission.datamodels import SubmissionRequest, SubmissionStatus

# submission model not needed in this router after refactor
from submission.service import SubmissionService
from challenge.service import get_challenge_service, ChallengeService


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
    request: Request,
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionStatus | None:
    user_id = request.state.session["uid"]
    if not user_id:
        deny()

    # Use the service helper which returns a SubmissionStatus with tries and limits
    status = await service.get_latest_with_limits(challenge_id=challenge_id, user_id=user_id)
    return status


@router.post("/{challenge_id}")
async def check_flag_submission(
    challenge_id: int,
    submission_request: SubmissionRequest,
    request: Request,
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionStatus:
    user_id = request.state.session["uid"]
    if not user_id:
        deny()

    await service.create(
        challenge_id=challenge_id,
        user_id=user_id,
        flag=submission_request.flag,
        has_succeeded=None,
    )

    # After creating a submission, return an updated SubmissionStatus
    status = await service.get_latest_with_limits(challenge_id=challenge_id, user_id=user_id)
    assert status is not None
    return status


def deny():
    raise HTTPException(status_code=401, detail="Not authenticated")
