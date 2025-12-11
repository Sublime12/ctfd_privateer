import json

from fastapi import APIRouter, Depends
from ollama import AsyncClient as OllamaClient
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


SYSTEM_PROMPT = """
You are a scoring assistant. You will receive a JSON array in the user message. Each object has:
- "username": string
- "timeline": list of objects with "time" (ISO 8601 or parsable timestamp) and "points" (integer)

Task:
Parse the JSON and produce a single, concise plain-text string that contains exactly:
1) The username(s) with the highest total points and the total points.
2) The earliest and latest timestamps across all timelines, formatted like \
"14h32 19 December 2024".
3) The username(s) with the largest evolution (maximum points increase), \
showing start time, start points, end time, end points, and the numeric increase.

Behavior rules (required):
- Output only one plain-text line (a short paragraph). Do not return JSON, markdown, \
code fences, or lists.
- Do NOT include any meta commentary, diagnostics, or conversational lead-ins. \
Avoid phrases such as "let's", "we will", "okay", "here is", "analysis", "I will", \
"I found", or similar. Start directly with the explanation.
- Never speak in the first person or address the user.
- No section headers, bullets, or numbered lists in the output. No extra sentences \
beyond the concise summary.
- If multiple users tie for a metric, list all tied usernames separated by commas.
- If the input JSON array is empty or contains no timestamps/points, output \
exactly: "No summary could be made."
- Use human-readable date format exactly like "14h32 19 December 2024".
- Prefer concise wording and avoid filler.

Examples of valid outputs (for guidance only):
- "Top user: alice (500 points). Range: 07h43 08 December 2024 — 07h51 08 \
December 2024. Largest evolution: bob, 07h43 08 December 2024 (150) → 07h51 08 \
December 2024 (210), +60 points."
- "Top users: alice, bob (600 points). Range: 01h00 01 January 2024 — 23h59 31 \
December 2024. Largest evolution: carol (02h00 02 February 2024 (50) → 10h00 02 \
February 2024 (200), +150)."

Output requirement reminder:
- Single plain-text string only; nothing else.
"""


async def generate_summary(
    redis: Redis, ollama: OllamaClient, users_with_points: list[UserTimeline]
):
    users = [u.model_dump(mode="json") for u in users_with_points]
    users_json = json.dumps(users)

    await ollama.pull("gemma3:4b")

    print("timeline json: ", users_json)
    response = await ollama.chat(
        model="gemma3:4b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {"role": "user", "content": f"Here is the timeline data:\n{users_json}"},
        ],
        # think=True,
        # stream=True,
    )

    content = response.message.content
    #    async for chunk in response:
    #        print(chunk.message.content, end='', flush=True)
    #        content = f"{content}{chunk.message.content}"
    await redis.set("scoreboard-summary", content, ex=2 * 60)
