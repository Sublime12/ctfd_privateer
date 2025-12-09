import datetime as dt
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from auth.models.user import User
from challenge.models.challenge import Challenge
from submission.models.submission import Submission
from submission.service import SubmissionService


class FakeScalars:
    def __init__(self, values):
        self.values = values

    def first(self):
        if isinstance(self.values, list):
            return self.values[0] if self.values else None
        return self.values

    def all(self):
        if isinstance(self.values, list):
            return self.values
        return [self.values]


class FakeResult:
    def __init__(
        self,
        scalars_value=None,
        scalar_one_value=None,
        scalar_one_or_none_value=None,
        rows=None,
    ):
        self._scalars_value = scalars_value
        self._scalar_one_value = scalar_one_value
        self._scalar_one_or_none_value = scalar_one_or_none_value
        self._rows = rows or []

    def scalars(self):
        return FakeScalars(self._scalars_value)

    def scalar_one(self):
        return self._scalar_one_value

    def scalar_one_or_none(self):
        return self._scalar_one_or_none_value

    def all(self):
        return self._rows


class FakeSession:
    def __init__(self, execute_results=None):
        self.execute_results = list(execute_results or [])
        self.added = []
        self.commits = 0

    async def execute(self, stmt):
        if not self.execute_results:
            raise AssertionError("No queued execute result")
        return self.execute_results.pop(0)

    def add(self, obj):
        self.added.append(obj)

    async def commit(self):
        self.commits += 1


class FakeChallengeService:
    def __init__(self, challenge):
        self.challenge = challenge
        self.called_with = []

    async def get_challenge(self, cid: int, **kwargs):
        self.called_with.append(cid)
        return self.challenge


async def make_user(username: str, affiliation: str = "") -> User:
    user = User()
    user.id = getattr(user, "id", 1)
    user.username = username
    if hasattr(user, "email"):
        user.email = f"{username}@example.com"
    if hasattr(user, "password_hash"):
        user.password_hash = "test-password-hash"
    if hasattr(user, "affiliation"):
        user.affiliation = affiliation
    if hasattr(user, "is_active"):
        user.is_active = True
    return user


async def make_challenge(
    cid: int = 1,
    name: str = "Test Challenge",
    flag: str = "FLAG{OK}",
    points: int = 100,
    max_submissions: int = 0,
) -> Challenge:
    ch = Challenge()
    ch.id = cid
    ch.name = name
    ch.description = "Test description"
    ch.visible = True
    ch.flag = flag
    ch.points = points
    ch.max_submissions = max_submissions
    ch.tags = []
    return ch


@pytest.mark.anyio
async def test_create_submission_success_from_flag():
    db = FakeSession()
    challenge = await make_challenge(flag="FLAG{OK}", max_submissions=0)
    chal_service = FakeChallengeService(challenge)
    service = SubmissionService(db, chal_service=chal_service)
    user = await make_user("alice")
    user.id = 42

    submission = await service.create(
        challenge_id=challenge.id,
        user_id=user.id,
        flag="FLAG{OK}",
        has_succeeded=None,
    )

    assert isinstance(submission, Submission)
    assert submission.user_id == user.id
    assert submission.challenge_id == challenge.id
    assert submission.has_succeeded is True
    assert db.commits == 1
    assert chal_service.called_with == [challenge.id]


@pytest.mark.anyio
async def test_create_submission_respects_max_submissions():
    execute_results = [
        FakeResult(scalar_one_value=0),
        FakeResult(scalar_one_value=1),
    ]
    db = FakeSession(execute_results=execute_results)
    challenge = await make_challenge(flag="FLAG{OK}", max_submissions=1)
    chal_service = FakeChallengeService(challenge)
    service = SubmissionService(db, chal_service=chal_service)
    user = await make_user("bob")
    user.id = 7

    first = await service.create(
        challenge_id=challenge.id,
        user_id=user.id,
        flag="FLAG{BAD}",
        has_succeeded=None,
    )
    assert first.has_succeeded is False

    with pytest.raises(HTTPException) as exc:
        await service.create(
            challenge_id=challenge.id,
            user_id=user.id,
            flag="FLAG{OK}",
            has_succeeded=None,
        )

    assert exc.value.status_code == 403
    assert "Max submissions" in exc.value.detail


@pytest.mark.anyio
async def test_get_latest_and_attempts():
    sub_latest = Submission()
    sub_latest.id = 10
    execute_results = [
        FakeResult(scalars_value=sub_latest),
        FakeResult(scalar_one_value=2),
    ]
    db = FakeSession(execute_results=execute_results)
    chal_service = FakeChallengeService(None)
    service = SubmissionService(db, chal_service=chal_service)

    latest = await service.get_latest(challenge_id=1, user_id=1)
    attempts = await service.get_attempts_count(challenge_id=1, user_id=1)

    assert latest is sub_latest
    assert attempts == 2


@pytest.mark.anyio
async def test_get_latest_with_limits():
    db = FakeSession()
    challenge = await make_challenge(flag="FLAG{OK}", max_submissions=5)
    chal_service = FakeChallengeService(challenge)
    service = SubmissionService(db, chal_service=chal_service)

    latest = Submission()
    latest.id = 33

    service.get_latest = AsyncMock(return_value=latest)
    service.get_attempts_count = AsyncMock(return_value=2)

    status = await service.get_latest_with_limits(challenge_id=1, user_id=1)

    assert status is not None
    assert status.tries_used == 2
    assert status.max_submissions == 5


@pytest.mark.anyio
async def test_user_points_and_total_points_and_solved_challenges():
    user = await make_user("eve")
    user.id = 3
    challenge1 = await make_challenge(cid=1, name="C1", flag="F1", points=50)
    challenge2 = await make_challenge(cid=2, name="C2", flag="F2", points=70)

    db = FakeSession(
        execute_results=[
            FakeResult(scalar_one_value=120),
            FakeResult(scalar_one_value=120),
            FakeResult(scalars_value=[challenge1, challenge2]),
        ]
    )
    service = SubmissionService(db, chal_service=FakeChallengeService(None))

    points1 = await service.get_user_points(user.id)
    points2 = await service.get_user_total_points(user.id)
    solved = await service.get_user_solved_challenges(user.id)

    assert points1 == 120
    assert points2 == 120
    solved_ids = {c.id for c in solved}
    assert solved_ids == {challenge1.id, challenge2.id}


@pytest.mark.anyio
async def test_user_attempt_totals():
    rows = [
        (True, 3),
        (False, 2),
    ]
    db = FakeSession(execute_results=[FakeResult(rows=rows)])
    service = SubmissionService(db, chal_service=FakeChallengeService(None))

    totals = await service.get_user_attempt_totals(user_id=1)

    assert totals["solve"] == 3
    assert totals["fail"] == 2


@pytest.mark.anyio
async def test_user_rank_found_and_not_found():
    db_found = FakeSession(execute_results=[FakeResult(scalar_one_or_none_value=3)])
    db_missing = FakeSession(execute_results=[FakeResult(scalar_one_or_none_value=None)])

    service_found = SubmissionService(db_found, chal_service=FakeChallengeService(None))
    service_missing = SubmissionService(db_missing, chal_service=FakeChallengeService(None))

    rank = await service_found.get_user_rank(user_id=1)
    rank_none = await service_missing.get_user_rank(user_id=2)

    assert rank == 3
    assert rank_none is None


@pytest.mark.anyio
async def test_user_score_timeline():
    t0 = dt.datetime(2025, 1, 1, 12, 0, 0, tzinfo=dt.UTC)
    t1 = dt.datetime(2025, 1, 1, 13, 0, 0, tzinfo=dt.UTC)
    rows = [
        (t0, 100),
        (t1, 50),
    ]
    db = FakeSession(execute_results=[FakeResult(rows=rows)])
    service = SubmissionService(db, chal_service=FakeChallengeService(None))

    timeline = await service.get_user_score_timeline(user_id=1)

    assert timeline == [
        {"time": t0.isoformat(), "points": 100},
        {"time": t1.isoformat(), "points": 150},
    ]


@pytest.mark.anyio
async def test_get_users_with_points_includes_zero_point_users():
    rows = [
        SimpleNamespace(username="scorer", affiliation="Team1", id=1, total_points=150),
        SimpleNamespace(username="nopoints", affiliation="Team2", id=2, total_points=0),
    ]
    db = FakeSession(execute_results=[FakeResult(rows=rows)])
    service = SubmissionService(db, chal_service=FakeChallengeService(None))

    users = await service.get_users_with_points()
    usernames = {u.username for u in users}

    assert "scorer" in usernames
    assert "nopoints" in usernames

    scorer_entry = next(u for u in users if u.username == "scorer")
    nopoints_entry = next(u for u in users if u.username == "nopoints")

    assert scorer_entry.total_points == 150
    assert nopoints_entry.total_points == 0
