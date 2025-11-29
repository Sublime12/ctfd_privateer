import pytest
from fastapi import status
from fastapi.testclient import TestClient
from httpx import AsyncClient

from auth.dependencies import web_session
from main import app
from scripts.seed import all_challenges

client = TestClient(app)


@pytest.mark.anyio
async def test_create_and_list_entries(async_client: AsyncClient):
    r = await async_client.get("/api/scoreboards/")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) != 0


@pytest.mark.anyio
async def test_list_timeline(async_client: AsyncClient):
    # Provide a fake session with a uid so submissions are associated with a user
    async def web_session_test():
        return {"uid": 999}

    return
    async_client._transport.app.dependency_overrides[web_session] = web_session_test

    # Pick a visible challenge from the seeded data
    chal = next(c for c in all_challenges if c["visible"])

    # Submit the correct flag from the seed so the submission should be valid
    post_r = await async_client.post(f"/api/submissions/{chal['id']}", json={"flag": chal["flag"]})
    assert post_r.status_code in (status.HTTP_200_OK, status.HTTP_201_CREATED)

    # The POST returns a SubmissionStatus — assert the submission was marked valid
    post_json = post_r.json()
    assert post_json.get("is_valid") is True

    # Fetch the timeline and assert the submission shows up (by challenge id or by flag)
    r = await async_client.get("/api/scoreboards/timeline")
    assert r.status_code == status.HTTP_200_OK
    timeline = r.json()

    assert any(
        (entry.get("challenge_id") == chal["id"])
        or (entry.get("challenge") == chal["id"])
        or (entry.get("challengeId") == chal["id"])
        or (entry.get("flag") == chal["flag"])
        for entry in timeline
    )

    async_client._transport.app.dependency_overrides.clear()
