from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from submission.datamodels import UserWithPoints
from submission.service import SubmissionService

router = APIRouter(prefix="/scoreboards")


async def get_submission_service(session: AsyncSession = Depends(get_session)):
    return SubmissionService(session)


@router.get("/", response_model=list[UserWithPoints])
async def list_scoreboard(
    top: int | None = None,
    submission_service: SubmissionService = Depends(get_submission_service),
):
    return await submission_service.get_users_with_points()


@router.get("/timeline")
async def get_all_users_timeline(
    submission_service: SubmissionService = Depends(get_submission_service),
):
    # TODO: dans une autre pr, mettre en cache le timeline
    return await submission_service.get_all_users_score_timelines()
