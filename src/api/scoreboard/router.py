from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from submission.datamodels import UserWithPoints
from submission.service import SubmissionService

router = APIRouter(prefix="/scoreboards")


async def get_submission_service():
    session: AsyncSession | None = None
    async for ses in get_session():
        session = ses
    assert session
    return SubmissionService(session)


@router.get("/", response_model=list[UserWithPoints])
async def list_scoreboard(
    top: int | None = None,
    submission_service: SubmissionService = Depends(get_submission_service),
):
    return await submission_service.get_users_with_points()
