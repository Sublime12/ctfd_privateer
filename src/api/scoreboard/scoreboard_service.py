import itertools
from datetime import UTC, datetime

from api.scoreboard.scoreboard_datamodels import (
    ScoreboardEntry,
    ScoreboardEntryCreate,
    ScoreboardEntryUpdate,
    SolveRecord,
)

_store: dict[int, ScoreboardEntry] = {}
_id_counter = itertools.count(1)


def _compute_score_and_last_solve(
    initial: int, solves: list[SolveRecord]
) -> tuple[int, datetime | None]:
    if not solves:
        return initial, None
    total = initial + sum(s.points for s in solves)
    last = max(s.solved_at for s in solves)
    return total, last


def list_entries(top: int | None = None) -> list[ScoreboardEntry]:
    items = list(_store.values())

    def sort_key(e: ScoreboardEntry):
        epoch = datetime.fromtimestamp(0, UTC)
        last = e.last_solve_at or epoch
        return (-e.score, -last.timestamp())

    items.sort(key=sort_key)
    if top is not None:
        return items[:top]
    return items


def create_entry(payload: ScoreboardEntryCreate) -> ScoreboardEntry:
    eid = next(_id_counter)
    now = datetime.now(UTC)
    solves: list[SolveRecord] = [
        s if hasattr(s, "challenge_id") else SolveRecord(**s) for s in payload.solves
    ]
    score, last = _compute_score_and_last_solve(payload.initial_score, solves)
    entry = ScoreboardEntry(
        id=eid,
        user_id=payload.user_id,
        username=payload.username,
        initial_score=payload.initial_score,
        solves=solves,
        score=score,
        last_solve_at=last,
        created_at=now,
        updated_at=None,
    )
    _store[eid] = entry
    return entry


def get_entry(eid: int) -> ScoreboardEntry | None:
    return _store.get(eid)


def update_entry(eid: int, payload: ScoreboardEntryUpdate) -> ScoreboardEntry | None:
    existing = _store.get(eid)
    if not existing:
        return None

    solves: list[SolveRecord] = list(existing.solves)

    username = payload.username if payload.username is not None else existing.username

    if payload.add_solve is not None:
        add_id = (
            payload.add_solve.challenge_id
            if hasattr(payload.add_solve, "challenge_id")
            else payload.add_solve.get("challenge_id")
        )
        if any(s.challenge_id == add_id for s in solves):
            raise ValueError("duplicate challenge_id in solves")
        add_obj = (
            payload.add_solve
            if hasattr(payload.add_solve, "challenge_id")
            else SolveRecord(**payload.add_solve)
        )
        solves.append(add_obj)

    if payload.remove_solve_challenge_id is not None:
        solves = [s for s in solves if s.challenge_id != payload.remove_solve_challenge_id]

    score, last = _compute_score_and_last_solve(existing.initial_score, solves)

    updated = ScoreboardEntry(
        id=existing.id,
        user_id=existing.user_id,
        username=username,
        initial_score=existing.initial_score,
        solves=solves,
        score=score,
        last_solve_at=last,
        created_at=existing.created_at,
        updated_at=datetime.now(UTC),
    )

    _store[eid] = updated
    return updated


def delete_entry(eid: int) -> bool:
    return _store.pop(eid, None) is not None
