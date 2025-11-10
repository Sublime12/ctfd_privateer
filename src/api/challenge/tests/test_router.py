import pytest
from fastapi import status
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

from main import app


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
    r = await async_client.get("/api/challenges/")
    assert r.status_code == status.HTTP_200_OK
    # TODO => setup something in test DB
    listed = r.json()
    assert len(listed) == 2


@pytest.mark.anyio
async def test_admin_can_set_visibility_and_non_admin_cannot_see(async_client: AsyncClient):
    # Admin hides the challenge
    headers = {"X-Admin": "true"}
    r = await async_client.patch(
        "/api/challenges/9/visibility", params={"visible": "false"}, headers=headers
    )
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["visible"] is False

    # Non-admin cannot see the hidden challenge
    r = await async_client.get("/api/challenges/9")
    assert r.status_code == status.HTTP_404_NOT_FOUND

    # Admin can still see it
    r = await async_client.get("/api/challenges/9", headers=headers)
    assert r.status_code == status.HTTP_200_OK


@pytest.mark.anyio
async def test_admin_can_update_challenge(async_client: AsyncClient):
    headers = {"X-Admin": "true"}
    r = await async_client.put("/api/challenges/9", json={"name": "Updated"}, headers=headers)
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["name"] == "Updated"


@pytest.mark.anyio
async def test_admin_can_delete_challenge(async_client: AsyncClient):
    headers = {"X-Admin": "true"}
    r = await async_client.delete("/api/challenges/9", headers=headers)
    assert r.status_code == status.HTTP_204_NO_CONTENT

    # Now not found for admin
    r = await async_client.get("/api/challenges/9", headers=headers)
    assert r.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.anyio
async def test_non_admin_cannot_create(async_client: AsyncClient):
    payload = {"name": "Challenge X", "description": "desc", "flag": "FLAG{test}"}
    r = await async_client.post("/api/challenges/", json=payload)
    assert r.status_code == status.HTTP_403_FORBIDDEN
