import pytest
from fastapi import status
from httpx import AsyncClient

from auth.dependencies import get_session
from scripts.seed import all_challenges


async def _create_challenge_as_admin(async_client: AsyncClient, payload=None):
    headers = {"X-Admin": "true"}
    if payload is None:
        payload = {"name": "Challenge 1", "description": "desc", "flag": "FLAG{test}"}
    r = await async_client.post("/api/challenges/", json=payload, headers=headers)
    assert r.status_code == status.HTTP_201_CREATED
    return r.json(), headers


@pytest.mark.anyio
async def test_admin_can_create_challenge(async_client: AsyncClient):
    # created, _ = await _create_challenge_as_admin()
    headers = {"X-Admin": "true"}
    payload = {"name": "Challenge 1", "description": "desc", "flag": "FLAG{test}"}
    r = await async_client.post("/api/challenges/", json=payload, headers=headers)
    assert r.status_code == status.HTTP_201_CREATED
    assert r.json()["name"] == "Challenge 1"


@pytest.mark.anyio
async def test_non_admin_can_list_visible_challenges(async_client: AsyncClient):
    async def request_session():
        return {"username": "simple.admin@privateer.localhost"}

    async_client._transport.app.dependency_overrides[get_session] = request_session
    r = await async_client.get("/api/challenges/")
    assert r.status_code == status.HTTP_200_OK
    # TODO => setup something in test DB
    listed = r.json()
    assert len(listed) == len([c for c in all_challenges if c["visible"]])

    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_non_admin_cannot_set_visibility(async_client: AsyncClient):
    async def request_session():
        return {"username": "simple.admin@privateer.localhost"}

    async_client._transport.app.dependency_overrides[get_session] = request_session
    # Admin hides the challenge
    headers = {}
    chal_simple = next(c for c in all_challenges if c["visible"])

    r = await async_client.patch(
        f"/api/challenges/{chal_simple['id']}/visibility",
        params={"visible": "false"},
        headers=headers,
    )
    assert r.status_code == status.HTTP_403_FORBIDDEN
    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_admin_can_set_visibility(async_client: AsyncClient):
    # Admin hides the challenge
    headers = {"X-Admin": "true"}
    chal_simple = next(c for c in all_challenges if c["visible"])

    r = await async_client.patch(
        f"/api/challenges/{chal_simple['id']}/visibility",
        params={"visible": "false"},
        headers=headers,
    )
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["visible"] is False


@pytest.mark.anyio
async def test_admin_can_update_challenge(async_client: AsyncClient):
    headers = {"X-Admin": "true"}
    chal_simple = next(c for c in all_challenges if c["visible"])
    r = await async_client.put(
        f"/api/challenges/{chal_simple['id']}", json={"name": "Updated"}, headers=headers
    )
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["name"] == "Updated"


@pytest.mark.anyio
async def test_admin_can_delete_challenge(async_client: AsyncClient):
    headers = {"X-Admin": "true"}
    chal_simple = next(c for c in all_challenges if c["visible"])
    r = await async_client.delete(f"/api/challenges/{chal_simple['id']}", headers=headers)
    assert r.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.anyio
async def test_non_admin_cannot_create(async_client: AsyncClient):
    async def request_session():
        return {"username": "simple.admin@privateer.localhost"}

    async_client._transport.app.dependency_overrides[get_session] = request_session
    payload = {"name": "Challenge X", "description": "desc", "flag": "FLAG{test}"}
    r = await async_client.post("/api/challenges/", json=payload)
    assert r.status_code == status.HTTP_403_FORBIDDEN
    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_non_admin_cannot_get_invisible(async_client: AsyncClient):
    async def request_session():
        return {"username": "simple.admin@privateer.localhost"}

    async_client._transport.app.dependency_overrides[get_session] = request_session
    chal_hidden = next(c for c in all_challenges if not c["visible"])
    r = await async_client.get(f"/api/challenges/{chal_hidden['id']}")
    assert r.status_code == status.HTTP_404_NOT_FOUND
    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_admin_can_get_invisible(async_client: AsyncClient):
    headers = {"X-Admin": "true"}
    chal_hidden = next(c for c in all_challenges if not c["visible"])
    r = await async_client.get(f"/api/challenges/{chal_hidden['id']}", headers=headers)
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["name"] == chal_hidden["name"]
