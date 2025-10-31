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


def find_entry_by_user(user_id: int) -> ScoreboardEntry | None:
    for e in _store.values():
        if e.user_id == user_id:
            return e
    return None


def _add_solve_to_entry(entry: ScoreboardEntry, solve: SolveRecord) -> ScoreboardEntry:
    if any(s.challenge_id == solve.challenge_id for s in entry.solves):
        raise ValueError("duplicate challenge_id in solves")
    solves = [*entry.solves, solve]
    score, last = _compute_score_and_last_solve(entry.initial_score, solves)
    updated = ScoreboardEntry(
        id=entry.id,
        user_id=entry.user_id,
        username=entry.username,
        initial_score=entry.initial_score,
        solves=solves,
        score=score,
        last_solve_at=last,
        created_at=entry.created_at,
        updated_at=datetime.now(UTC),
    )
    _store[entry.id] = updated
    return updated


def _remove_solve_from_entry(entry: ScoreboardEntry, challenge_id: int) -> ScoreboardEntry:
    solves = [s for s in entry.solves if s.challenge_id != challenge_id]
    score, last = _compute_score_and_last_solve(entry.initial_score, solves)
    updated = ScoreboardEntry(
        id=entry.id,
        user_id=entry.user_id,
        username=entry.username,
        initial_score=entry.initial_score,
        solves=solves,
        score=score,
        last_solve_at=last,
        created_at=entry.created_at,
        updated_at=datetime.now(UTC),
    )
    _store[entry.id] = updated
    return updated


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
    entry = existing

    if payload.add_solve is not None:
        add_obj = (
            payload.add_solve
            if hasattr(payload.add_solve, "challenge_id")
            else SolveRecord(**payload.add_solve)
        )
        entry = _add_solve_to_entry(entry, add_obj)

    if payload.remove_solve_challenge_id is not None:
        entry = _remove_solve_from_entry(entry, payload.remove_solve_challenge_id)

    if payload.username is not None and payload.username != entry.username:
        updated = ScoreboardEntry(
            id=entry.id,
            user_id=entry.user_id,
            username=payload.username,
            initial_score=entry.initial_score,
            solves=entry.solves,
            score=entry.score,
            last_solve_at=entry.last_solve_at,
            created_at=entry.created_at,
            updated_at=datetime.now(UTC),
        )
        _store[entry.id] = updated
        entry = updated

    return entry


def delete_entry(eid: int) -> bool:
    return _store.pop(eid, None) is not None
