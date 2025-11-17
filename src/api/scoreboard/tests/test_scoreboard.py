import itertools
from datetime import UTC, datetime, timedelta

import pytest

from scoreboard import service as sb
from scoreboard.datamodels import (
    ScoreboardEntryCreate,
    ScoreboardEntryUpdate,
    SolveRecord,
)


@pytest.fixture(autouse=True)
def reset_store():
    sb._store.clear()
    sb._id_counter = itertools.count(1)


def make_solve(challenge_id: int, points: int, solved_at: datetime | None = None) -> SolveRecord:
    return SolveRecord(
        challenge_id=challenge_id,
        points=points,
        solved_at=solved_at or datetime.now(UTC),
    )


def test_create_entry_with_no_solves():
    payload = ScoreboardEntryCreate(
        user_id=1,
        username="alice",
        initial_score=10,
        solves=[],
    )

    entry = sb.create_entry(payload)

    assert entry.id == 1
    assert entry.user_id == 1
    assert entry.username == "alice"
    assert entry.initial_score == 10
    assert entry.score == 10
    assert entry.solves == []
    assert entry.last_solve_at is None
    assert entry.created_at is not None
    assert entry.updated_at is None
    assert sb.get_entry(entry.id) is entry


def test_create_entry_with_solves_and_dicts():
    t1 = datetime(2025, 1, 1, 12, 0, tzinfo=UTC)
    t2 = datetime(2025, 1, 2, 12, 0, tzinfo=UTC)

    solves = [
        make_solve(1, 50, t1),
        {"challenge_id": 2, "points": 30, "solved_at": t2},
    ]

    payload = ScoreboardEntryCreate(
        user_id=2,
        username="bob",
        initial_score=20,
        solves=solves,
    )

    entry = sb.create_entry(payload)

    assert entry.score == 20 + 50 + 30
    assert entry.last_solve_at == t2
    assert len(entry.solves) == 2
    assert all(isinstance(s, SolveRecord) for s in entry.solves)


def test_find_entry_by_user_and_get_entry():
    payload1 = ScoreboardEntryCreate(
        user_id=10,
        username="user10",
        initial_score=0,
        solves=[],
    )
    payload2 = ScoreboardEntryCreate(
        user_id=20,
        username="user20",
        initial_score=0,
        solves=[],
    )

    e1 = sb.create_entry(payload1)
    e2 = sb.create_entry(payload2)

    found = sb.find_entry_by_user(20)
    assert found is e2

    assert sb.get_entry(e1.id) is e1
    assert sb.get_entry(9999) is None


def test_list_entries_sorted_by_score_and_last_solve():
    base = datetime(2025, 1, 1, 12, 0, tzinfo=UTC)

    p1 = ScoreboardEntryCreate(
        user_id=1,
        username="a",
        initial_score=0,
        solves=[make_solve(1, 100, base + timedelta(hours=1))],
    )
    p2 = ScoreboardEntryCreate(
        user_id=2,
        username="b",
        initial_score=0,
        solves=[make_solve(2, 100, base + timedelta(hours=2))],
    )
    p3 = ScoreboardEntryCreate(
        user_id=3,
        username="c",
        initial_score=50,
        solves=[],
    )

    e1 = sb.create_entry(p1)
    e2 = sb.create_entry(p2)
    e3 = sb.create_entry(p3)

    entries = sb.list_entries()
    assert entries == [e2, e1, e3]

    top2 = sb.list_entries(top=2)
    assert top2 == [e2, e1]


def test_add_solve_to_entry_updates_score_and_last_solve():
    t1 = datetime(2025, 1, 1, 12, 0, tzinfo=UTC)
    t2 = datetime(2025, 1, 1, 13, 0, tzinfo=UTC)

    payload = ScoreboardEntryCreate(
        user_id=1,
        username="alice",
        initial_score=10,
        solves=[make_solve(1, 20, t1)],
    )
    entry = sb.create_entry(payload)

    new_solve = make_solve(2, 30, t2)
    updated = sb.update_entry(
        entry.id,
        ScoreboardEntryUpdate(add_solve=new_solve, remove_solve_challenge_id=None, username=None),
    )

    assert updated is not None
    assert updated.score == 10 + 20 + 30
    assert updated.last_solve_at == t2
    assert len(updated.solves) == 2
    assert updated.updated_at is not None
    assert sb.get_entry(entry.id) is updated


def test_add_solve_rejects_duplicate_challenge_id():
    t = datetime(2025, 1, 1, 12, 0, tzinfo=UTC)
    payload = ScoreboardEntryCreate(
        user_id=1,
        username="alice",
        initial_score=0,
        solves=[make_solve(1, 50, t)],
    )
    entry = sb.create_entry(payload)

    dup_solve = make_solve(1, 30, t + timedelta(hours=1))
    with pytest.raises(ValueError):
        sb.update_entry(
            entry.id,
            ScoreboardEntryUpdate(
                add_solve=dup_solve, remove_solve_challenge_id=None, username=None
            ),
        )


def test_remove_solve_from_entry_recomputes_score_and_last_solve():
    t1 = datetime(2025, 1, 1, 12, 0, tzinfo=UTC)
    t2 = datetime(2025, 1, 1, 13, 0, tzinfo=UTC)

    solves = [
        make_solve(1, 40, t1),
        make_solve(2, 60, t2),
    ]
    payload = ScoreboardEntryCreate(
        user_id=1,
        username="alice",
        initial_score=10,
        solves=solves,
    )
    entry = sb.create_entry(payload)

    updated = sb.update_entry(
        entry.id,
        ScoreboardEntryUpdate(add_solve=None, remove_solve_challenge_id=2, username=None),
    )

    assert updated is not None
    assert updated.score == 10 + 40
    assert updated.last_solve_at == t1
    assert len(updated.solves) == 1
    assert updated.solves[0].challenge_id == 1


def test_update_username_changes_entry_and_sets_updated_at():
    payload = ScoreboardEntryCreate(
        user_id=1,
        username="oldname",
        initial_score=0,
        solves=[],
    )
    entry = sb.create_entry(payload)

    updated = sb.update_entry(
        entry.id,
        ScoreboardEntryUpdate(add_solve=None, remove_solve_challenge_id=None, username="newname"),
    )

    assert updated is not None
    assert updated.username == "newname"
    assert updated.updated_at is not None
    assert updated.created_at == entry.created_at


def test_update_entry_not_found_returns_none():
    res = sb.update_entry(
        999,
        ScoreboardEntryUpdate(add_solve=None, remove_solve_challenge_id=None, username="x"),
    )
    assert res is None


def test_delete_entry_removes_from_store_and_returns_flag():
    payload = ScoreboardEntryCreate(
        user_id=1,
        username="alice",
        initial_score=0,
        solves=[],
    )
    entry = sb.create_entry(payload)

    assert sb.get_entry(entry.id) is not None
    deleted = sb.delete_entry(entry.id)
    assert deleted is True
    assert sb.get_entry(entry.id) is None

    assert sb.delete_entry(999) is False
