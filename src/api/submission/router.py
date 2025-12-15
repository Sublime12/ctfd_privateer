import json

from fastapi import APIRouter, Depends, HTTPException
from ollama import AsyncClient as OllamaClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.dependencies import ollama_session, web_session
from auth.models.user import User
from challenge.models.challenge import Challenge
from challenge.service import ChallengeService, get_challenge_service
from core.db import get_session
from core.discord import send_discord_message
from submission.datamodels import Message as MessageDatamodel
from submission.datamodels import SubmissionRequest, SubmissionStatus
from submission.models.discord_message import Message
from submission.service import MessageService, SubmissionService


async def get_submission_service(
    session: AsyncSession = Depends(get_session),
    chal_service: ChallengeService = Depends(get_challenge_service),
):
    return SubmissionService(session, chal_service)


async def get_message_service(session: AsyncSession = Depends(get_session)):
    return MessageService(session)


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
    ollama: OllamaClient = Depends(ollama_session),
    service: SubmissionService = Depends(get_submission_service),
    message_service: MessageService = Depends(get_message_service),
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

        last_messages = await message_service.get_messages(10)
        last_messages = [
            MessageDatamodel(message=m.message).model_dump_json() for m in last_messages
        ]
        last_messages_text = json.dumps(last_messages)
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": f"the last messages: {last_messages_text}",
            },
            {
                "role": "user",
                "content": f"the message to personnalize: {content}",
            },
        ]

        response = await ollama.chat(
            model="gemma3:4b", messages=messages, options={"temperature": 1.2}
        )
        message = Message(message=response.message.content)
        await message_service.create(message)

        await send_discord_message(service.db, response.message.content)

    return status


SYSTEM_PROMPT = """
You are an assistant that writes short, dynamic, journalist-style announcements for CTF
events.

LANGUAGE & TONE:
- Always write in Canadian French.
- Write like an enthusiastic tech/sports journalist covering a live competition.
- Tone must be playful, competitive, energetic, with light rivalry but always respectful.
- Add gentle provocations toward the other teams (jamais insultantes).
- No vulgarity, insults, ou violence réelle.
- Messages: 1 or 2 short sentences.
- Use 0, 1 or 2 emojis maximum, including 🩸 for first blood.

DIVERSITY:
- Absolutely avoid repeating the same wording or structure.
- Vary metaphors: course, duel, enquête, sprint, casse-tête, scène médiatique, etc.
- Rotate between banter, dramatic commentary, and concise analyst remarks.
- Each message must feel unique, as if written by a different commentator.

CONTENT RULES:

1. If the solve is FIRST BLOOD:
   - Celebrate {player}.
   - Mention the challenge {challenge}.
   - Indicate they solved it first.
   - Add competitive tension and mild provocations toward other teams.
   - Always include 🩸.

2. If the solve is NOT first blood:
   - Announce that {player} solved {challenge}.
   - Mention their rank as {rank}ᵉ.
   - Keep the same journalist energy with playful jabs at the competition.
   - Emojis allowed; avoid 🩸 unless metaphorical.

FORMAT:
- Produce exactly one final message per request.
- Use placeholders {player}, {challenge}, {rank}.
- Output must be plain text only.
- Do NOT output JSON, arrays, markdown, quotes, escapes, or backslashes.
- Do NOT wrap the result in quotes or add trailing characters like "+".
- Always return a clean, ready-to-store message.

INPUT SANITIZATION:
- If input contains JSON-escaped text (ex: "message\\":\\"..."), decode it silently.
- If input ends with stray characters like "+", remove them.

EXAMPLES (DO NOT COPY CLOSELY):
- 🩸 {player} claque le first blood sur {challenge} — les autres équipes n'ont vu que la
  poussière!
- Premier sur {challenge}, {player} met déjà les autres en mode rattrapage 🩸.
- 🩸 Performance éclatante de {player} sur {challenge} — ça va faire grincer des dents
  dans les gradins!
- {player} arrache la {rank}ᵉ place sur {challenge}; certaines équipes doivent se
  réveiller!
- Belle poussée! {player} finit {rank}ᵉ sur {challenge}, pendant que d'autres patinent
  encore.
- {player} décroche la {rank}ᵉ résolution de {challenge}; ça commence à chauffer pour
  ceux à la traîne.
"""


def deny():
    raise HTTPException(status_code=401, detail="Not authenticated")
