from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from submission.service import SubmissionService

router = APIRouter()


async def get_submission_service():
    session: AsyncSession | None = None
    async for ses in get_session():
        session = ses
    assert session
    return SubmissionService(session)


@router.get("/profile")
async def get_my_profile(
    request: Request,
    submission_service: SubmissionService = Depends(get_submission_service),
):
    user_id = request.state.session["uid"]
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    totals = await submission_service.get_user_attempt_totals(user_id)
    data = [
        {"name": "Fail", "total": totals["fail"]},
        {"name": "Solve", "total": totals["solve"]},
    ]

    solved_rows = await submission_service.get_user_solves(user_id)
    solves = [
        {
            "id": challenge.id,
            "challenge": challenge.name,
            "points": challenge.points,
            "time": solved_at.isoformat() if solved_at else None,
        }
        for challenge, solved_at in solved_rows
    ]

    total_points = await submission_service.get_user_total_points(user_id)
    rank = await submission_service.get_user_rank(user_id)
    score_history = await submission_service.get_user_score_timeline(user_id)

    return {
        "data": data,
        "solves": solves,
        "points": total_points,
        "rank": rank,
        "history": score_history,
    }

