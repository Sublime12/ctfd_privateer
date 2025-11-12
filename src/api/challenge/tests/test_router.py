import pytest
from fastapi import Depends, status
from httpx import AsyncClient

from scripts.seed import all_challenges
from auth.dependencies import get_user_role, web_session


@pytest.mark.anyio
async def test_admin_can_create_challenge(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'admin'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    payload = {"name": "Challenge 1", "description": "desc", "flag": "FLAG{test}"}
    r = await async_client.post("/api/challenges/", json=payload)
    assert r.status_code == status.HTTP_201_CREATED
    assert r.json()["name"] == "Challenge 1"


@pytest.mark.anyio
async def test_non_admin_can_list_visible_challenges(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'user'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    r = await async_client.get("/api/challenges/")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == len([c for c in all_challenges if c["visible"]])

    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_non_admin_cannot_set_visibility(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'user'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    chal_simple = next(c for c in all_challenges if c["visible"])

    r = await async_client.patch(
        f"/api/challenges/{chal_simple['id']}/visibility",
        params={"visible": "false"},
    )
    assert r.status_code == status.HTTP_403_FORBIDDEN
    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_admin_can_set_visibility(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'admin'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    # Admin hides the challenge
    chal_simple = next(c for c in all_challenges if c["visible"])

    r = await async_client.patch(
        f"/api/challenges/{chal_simple['id']}/visibility",
        params={"visible": "false"},
    )
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["visible"] is False


@pytest.mark.anyio
async def test_admin_can_update_challenge(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'admin'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    chal_simple = next(c for c in all_challenges if c["visible"])
    r = await async_client.put(
        f"/api/challenges/{chal_simple['id']}", json={"name": "Updated"}
    )
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["name"] == "Updated"


@pytest.mark.anyio
async def test_admin_can_delete_challenge(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'admin'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    chal_simple = next(c for c in all_challenges if c["visible"])
    r = await async_client.delete(f"/api/challenges/{chal_simple['id']}")
    assert r.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.anyio
async def test_non_admin_cannot_create(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'user'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    payload = {"name": "Challenge X", "description": "desc", "flag": "FLAG{test}"}
    r = await async_client.post("/api/challenges/", json=payload)
    assert r.status_code == status.HTTP_403_FORBIDDEN
    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_non_admin_cannot_get_invisible(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return 'user'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    chal_hidden = next(c for c in all_challenges if not c["visible"])
    r = await async_client.get(f"/api/challenges/{chal_hidden['id']}")
    assert r.status_code == status.HTTP_404_NOT_FOUND
    async_client._transport.app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_admin_can_get_invisible(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        print('local override in test')
        return 'admin'
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test 
    chal_hidden = next(c for c in all_challenges if not c["visible"])
    r = await async_client.get(f"/api/challenges/{chal_hidden['id']}")
    assert r.status_code == status.HTTP_200_OK
    assert r.json()["name"] == chal_hidden["name"]
    async_client._transport.app.dependency_overrides.clear()
