from datetime import UTC, datetime

from api.scoreboard import scoreboard_service
from api.scoreboard.scoreboard_datamodels import (
    ScoreboardEntry,
    SolveRecord,
)


def record_solve(
    user_id: int, challenge_id: int, points: int, solved_at: datetime | None = None
) -> ScoreboardEntry:
    if solved_at is None:
        solved_at = datetime.now(UTC)

    entry = scoreboard_service.find_entry_by_user(user_id)
    if entry is None:
        payload = scoreboard_service.ScoreboardEntryCreate(
            user_id=user_id, username=None, initial_score=0, solves=[]
        )
        entry = scoreboard_service.create_entry(payload)

    solve = SolveRecord(challenge_id=challenge_id, points=points, solved_at=solved_at)
    return scoreboard_service._add_solve_to_entry(entry, solve)


def remove_solve(user_id: int, challenge_id: int) -> ScoreboardEntry:
    entry = scoreboard_service.find_entry_by_user(user_id)
    if entry is None:
        raise ValueError("no scoreboard entry for user")
    return scoreboard_service._remove_solve_from_entry(entry, challenge_id)
