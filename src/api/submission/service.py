from datetime import UTC, datetime

from scoreboard.datamodels import (
    ScoreboardEntry,
    SolveRecord,
)

from . import service


def record_solve(
    user_id: int, challenge_id: int, points: int, solved_at: datetime | None = None
) -> ScoreboardEntry:
    if solved_at is None:
        solved_at = datetime.now(UTC)

    entry = service.find_entry_by_user(user_id)
    if entry is None:
        payload = service.ScoreboardEntryCreate(
            user_id=user_id, username=None, initial_score=0, solves=[]
        )
        entry = service.create_entry(payload)

    solve = SolveRecord(challenge_id=challenge_id, points=points, solved_at=solved_at)
    return service._add_solve_to_entry(entry, solve)


def remove_solve(user_id: int, challenge_id: int) -> ScoreboardEntry:
    entry = service.find_entry_by_user(user_id)
    if entry is None:
        raise ValueError("no scoreboard entry for user")
    return service._remove_solve_from_entry(entry, challenge_id)
