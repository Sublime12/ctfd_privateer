from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from submission.datamodels import SubmissionRequest, SubmissionStatus
from submission.models.submission import Submission
from submission.service import SubmissionService


async def get_submission_service():
    session: AsyncSession | None = None
    async for ses in get_session():
        session = ses
    assert session
    print('session type in : ', type(session))
    return SubmissionService(session)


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

    latest_submission: Submission | None = await service.get_latest(
        challenge_id=challenge_id, user_id=user_id
    )
    if not latest_submission:
        return None

    return SubmissionStatus.from_submission(latest_submission)


@router.post("/{challenge_id}")
async def ckeck_flag_submission(
    challenge_id: int, 
    submission_request: SubmissionRequest, 
    request: Request,
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionStatus:
    user_id = request.state.session["uid"]
    if not user_id:
        deny()

    submission = await service.create(
        challenge_id=challenge_id,
        user_id=user_id,
        flag=submission_request.flag,
        has_succeeded=None,
    )

    return SubmissionStatus.from_submission(submission)


def deny():
    raise HTTPException(status_code=401, detail="Not authenticated")
