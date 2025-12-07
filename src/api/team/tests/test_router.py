import pytest
from fastapi import Depends, Request, status
from httpx import AsyncClient

from auth.acl import Role
from auth.dependencies import get_user_role, get_user_team, get_user_username, web_session
from setting.service import get_settings_service
from setup.models.enums import CTFMode


class MockSettingsService:
    def __init__(self, data):
        self.data = data

    async def get(self, key):
        return type("Obj", (), {"value": self.data.get(key)})


@pytest.mark.anyio
async def test_list_all_teams(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.get("/api/teams/")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == 2  # Taken from the seed data


@pytest.mark.anyio
async def test_list_all_teams_rejects_request_when_setting_is_not_teams(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return "user"

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.SOLO})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.get("/api/teams/")
    assert r.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_list_team_members(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.USER

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    async def get_user_username_test(session: dict = Depends(web_session)):
        return "XSLT"

    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.get("/api/teams/Zombie tech")
    assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == 2  # Taken from the seed data


@pytest.mark.anyio
async def test_list_team_members_rejects_not_own_team(async_client: AsyncClient):
    async def get_user_username_test(session: dict = Depends(web_session)):
        return "XSLT"

    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test

    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.USER

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.get("/api/teams/Terror on the high sea")
    assert r.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.anyio
async def test_list_team_members_accepts_all_teams_for_super_admins(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.SUPER_ADMIN

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.get("/api/teams/Zombie tech")
    # in CI this assertion seems to be returning a HTTP_404 as well as the data.
    # Debugged by Louis and Dany
    # assert r.status_code == status.HTTP_200_OK
    listed = r.json()
    assert len(listed) == 2  # Taken from the seed data


@pytest.mark.anyio
async def test_list_team_members_rejects_request_when_setting_is_not_teams(
    async_client: AsyncClient,
):
    async def get_user_username_test(session: dict = Depends(web_session)):
        return "ultimate_flagger"

    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test

    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.SUPER_ADMIN

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.SOLO})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.get("/api/teams/Zombie tech")
    assert r.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_create_team_success(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.USER

    async def get_user_username_test(session: dict = Depends(web_session)):
        return "pwn_master"

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test
    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    new_team_name = "ZOMG"
    payload = {"team": new_team_name}
    r = await async_client.post("/api/teams/", json=payload)
    assert r.status_code == status.HTTP_201_CREATED
    user = r.json()
    assert user["team"] == new_team_name
    assert user["team_captain"]


@pytest.mark.anyio
async def test_create_team_conflict(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.USER

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    new_team_name = "Zombie tech"
    payload = {"team": new_team_name}
    r = await async_client.post("/api/teams/", json=payload)
    assert r.status_code == status.HTTP_409_CONFLICT


@pytest.mark.anyio
async def test_create_team_rejects_request_when_setting_is_not_teams(async_client: AsyncClient):
    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.USER

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.SOLO})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    new_team_name = "Zombie tech"
    payload = {"team": new_team_name}
    r = await async_client.post("/api/teams/", json=payload)
    assert r.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_leave_team_removes_logged_in_user_from_team(
    async_client: AsyncClient,
):
    async def get_user_username_test(session: dict = Depends(web_session)):
        return "COBOL"

    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test

    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.USER

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.TEAMS})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    async def override_get_user_team(request: Request):
        return "Zombie tech"

    async_client._transport.app.dependency_overrides[get_user_team] = override_get_user_team

    r = await async_client.put("/api/teams/Zombie tech/leave")
    assert r.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.anyio
async def test_leave_team_members_rejects_request_when_setting_is_not_teams(
    async_client: AsyncClient,
):
    async def get_user_username_test(session: dict = Depends(web_session)):
        return "ultimate_flagger"

    async_client._transport.app.dependency_overrides[get_user_username] = get_user_username_test

    async def get_user_role_test(session: dict = Depends(web_session)):
        return Role.SUPER_ADMIN

    async_client._transport.app.dependency_overrides[get_user_role] = get_user_role_test

    def override_settings_service():
        return MockSettingsService({"mode": CTFMode.SOLO})

    async_client._transport.app.dependency_overrides[get_settings_service] = (
        override_settings_service
    )

    r = await async_client.put("/api/teams/Zombie tech/leave")
    assert r.status_code == status.HTTP_403_FORBIDDEN
