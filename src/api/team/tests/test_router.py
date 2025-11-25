import pytest
from fastapi import Depends, Request, status
from fastapi.testclient import TestClient
from httpx import AsyncClient
from scripts.seed import all_users
from auth.dependencies import get_user_role, get_user_username, web_session, get_user_team


@pytest.mark.anyio
async def test_list_all_teams(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    r = await async_client.get("/api/teams/")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == 2  # Taken from the seed data


@pytest.mark.anyio
async def test_list_team_members(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test
    async def get_user_team_test(session: dict = Depends(web_session)):
        return "Zombie tech"
    async_client._transport.app.dependency_overrides[get_user_team] = get_user_team_test

    r = await async_client.get("/api/teams/Zombie tech")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == 2  # Taken from the seed data


@pytest.mark.anyio
async def test_list_team_members_rejects_not_own_team(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test
    async def get_user_team_test(session: dict = Depends(web_session)):
        return "Alive tech"
    async_client._transport.app.dependency_overrides[get_user_team] = get_user_team_test

    r = await async_client.get("/api/teams/Zombie tech")
    assert r.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.anyio
async def test_list_team_members_accepts_all_teams_for_super_admins(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "sa"
    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test
    async def get_user_team_test(session: dict = Depends(web_session)):
        return "Alive tech"
    async_client._transport.app.dependency_overrides[get_user_team] = get_user_team_test

    r = await async_client.get("/api/teams/Zombie tech")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == 2  # Taken from the seed data


@pytest.mark.anyio
async def test_create_team_success(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"

    async def get_user_username_test(session: dict = Depends(web_session)):
        return "pwn_master"

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test
    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test
    new_team_name = 'ZOMG'
    payload = {'team': new_team_name}
    r = await async_client.post("/api/teams/", json=payload)
    assert r.status_code == status.HTTP_201_CREATED
    user = r.json()
    assert user['team'] == new_team_name
    assert user['team_captain']


@pytest.mark.anyio
async def test_create_team_conflict(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test
    new_team_name = 'Zombie tech'
    payload = {'team': new_team_name}
    r = await async_client.post("/api/teams/", json=payload)
    assert r.status_code == status.HTTP_409_CONFLICT
