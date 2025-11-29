import datetime as dt

import pytest
from fastapi import status
from starlette.middleware.base import BaseHTTPMiddleware

from main import app
from submission.service import SubmissionService
from summary.router import get_submission_service


class MockSessionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        if not hasattr(request.state, "session"):
            request.state.session = {"uid": 1}
        return await call_next(request)


app.add_middleware(MockSessionMiddleware)


class FakeSubmissionService:
    async def get_user_attempt_totals(self, user_id: int):
        assert user_id == 1
        return {"fail": 3, "solve": 5}

    async def get_user_solves(self, user_id: int):
        assert user_id == 1
        Challenge = type(
            "Challenge",
            (),
            {"id": 10, "name": "Warmup", "points": 100},
        )
        return [
            (Challenge, dt.datetime(2025, 1, 1, 12, 0, 0)),
        ]

    async def get_user_total_points(self, user_id: int):
        return 500

    async def get_user_rank(self, user_id: int):
        return 7

    async def get_user_score_timeline(self, user_id: int):
        return [
            {"time": "2025-01-01T12:00:00", "score": 100},
            {"time": "2025-01-02T12:00:00", "score": 500},
        ]


async def override_get_submission_service() -> SubmissionService:
    return FakeSubmissionService()  # type: ignore[return-value]


@pytest.mark.anyio
async def test_profile_returns_expected_shape(async_client):
    app.dependency_overrides[get_submission_service] = override_get_submission_service

    resp = await async_client.get("/profile")
    assert resp.status_code == status.HTTP_200_OK

    body = resp.json()

    # basic shape
    assert set(body.keys()) == {"data", "solves", "points", "rank", "history"}

    assert body["data"] == [
        {"name": "Fail", "total": 3},
        {"name": "Solve", "total": 5},
    ]

    assert body["points"] == 500
    assert body["rank"] == 7
    assert body["history"] == [
        {"time": "2025-01-01T12:00:00", "score": 100},
        {"time": "2025-01-02T12:00:00", "score": 500},
    ]

    assert body["solves"] == [
        {
            "id": 10,
            "challenge": "Warmup",
            "points": 100,
            "time": "2025-01-01T12:00:00",
        }
    ]

    app.dependency_overrides.pop(get_submission_service, None)
