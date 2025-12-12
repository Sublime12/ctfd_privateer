import pytest
from fastapi import status
from fastapi.testclient import TestClient
from httpx import AsyncClient

from auth.dependencies import ollama_session, web_session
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
    async def web_session_test():
        return {"uid": 1}

    async def ollama_session_mock():
        class MockOllamaClient:
            async def chat(self, model, messages, options=None):
                return type(
                    "Resp", (), {"message": type("Msg", (), {"content": "Mocked Ollama reply"})()}
                )()

        return MockOllamaClient()

    async_client._transport.app.dependency_overrides[ollama_session] = ollama_session_mock
    async_client._transport.app.dependency_overrides[web_session] = web_session_test

    chal = next(c for c in all_challenges if c["visible"])
    post_r = await async_client.post(f"/api/submissions/{chal['id']}", json={"flag": chal["flag"]})
    assert post_r.status_code in (status.HTTP_200_OK, status.HTTP_201_CREATED)
    post_json = post_r.json()
    assert post_json.get("is_valid") is True

    r = await async_client.get("/api/scoreboards/timeline")
    assert r.status_code == status.HTTP_200_OK
    timeline = r.json()

    user_entry = next((u for u in timeline if u.get("user_id") == 1), None)
    assert user_entry is not None, f"no timeline entry for user 1; timeline={timeline!r}"
    assert isinstance(user_entry.get("timeline"), list)
    assert any(pt.get("points") >= chal["points"] for pt in user_entry["timeline"]), (
        f"no timeline point with points={chal['points']} in {user_entry['timeline']!r}"
    )

    async_client._transport.app.dependency_overrides.clear()
