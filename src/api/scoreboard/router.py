import json

from fastapi import APIRouter, Depends
from ollama import Client as OllamaClient
from pydantic import BaseModel
from redis.asyncio.client import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from auth.dependencies import redis_session
from core.db import get_session
from submission.datamodels import UserTimeline, UserWithPoints
from submission.service import SubmissionService

router = APIRouter(prefix="/scoreboards")


async def get_submission_service(session: AsyncSession = Depends(get_session)):
    return SubmissionService(session)


class ScoreboardSummary(BaseModel):
    summary: str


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
    return await submission_service.get_all_users_score_timelines()


@router.post("/summary")
async def get_or_generate_summary(
    redis: Redis = Depends(redis_session),
    submission_service: SubmissionService = Depends(get_submission_service),
) -> ScoreboardSummary:
    result: str = await redis.get("scoreboard-summary")
    if result:
        summary = ScoreboardSummary(summary=result)
        return summary

    ollama = OllamaClient(
        host="http://ollama:11434",
    )

    users_with_points = await submission_service.get_all_users_score_timelines()
    await generate_summary(redis, ollama, users_with_points)

    result: str = await redis.get("scoreboard-summary")
    assert result is not None
    return ScoreboardSummary(summary=result)


SYSTEM_PROMPT = (
    "You are a scoring assistant. "
    "You will receive a **JSON array** in the user message. "
    "Each object has 'username' and a 'timeline' list with 'time' and 'points'. "
    "Parse the JSON and produce a concise single string containing: "
    "1) The user with the most total points, "
    "2) The earliest and latest timestamp across all timelines, "
    "3) The user with the largest evolution (max points increase). "
    "If the json array is empty, return that no summary could be made "
    "Do not add explanations, do not return markdown or code blocks. "
    "Output only plain text."
)


async def generate_summary(
    redis: Redis, ollama: OllamaClient, users_with_points: list[UserTimeline]
):
    users = [u.model_dump(mode="json") for u in users_with_points]
    users_json = json.dumps(users)

    response = ollama.chat(
        model="gemma3:1b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {"role": "user", "content": f"Here is the timeline data:\n{users_json}"},
        ],
    )

    content = response.message.content
    assert content
    await redis.set("scoreboard-summary", content, ex=2 * 60)
