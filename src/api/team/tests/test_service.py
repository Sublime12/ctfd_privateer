from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import HTTPException, status

from auth.acl import Role
from auth.datamodels import UserUpdate
from auth.models import User
from team.datamodels import TeamCreate, TeamLeave
from team.service import TeamService


@pytest.fixture
def mock_db():
    """Returns a mock AsyncSession."""
    db = AsyncMock()
    return db


@pytest.fixture
def service(mock_db):
    """TeamService with Dependencies fulfilled by mocks."""
    service = TeamService(mock_db)
    service.user_service = AsyncMock()
    return service


@pytest.mark.anyio
async def test_get_all(service, mock_db):
    execute_result = MagicMock()
    execute_result.all.return_value = [
        ("Red", 3),
        ("Blue", 1),
    ]

    mock_db.execute = AsyncMock(return_value=execute_result)

    result = await service.get_all()

    assert len(result) == 2
    assert result[0].name == "Red"
    assert result[0].member_count == 3
    assert result[1].name == "Blue"
    assert result[1].member_count == 1

    mock_db.execute.assert_called_once()


@pytest.mark.anyio
async def test_get_members(service, mock_db):
    fake_users = [
        User(username="Davey jones", team="Red", team_captain=True),
        User(username="Rioter", team="Red", team_captain=False),
    ]

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = fake_users
    mock_db.execute.return_value = mock_result

    result = await service.get_members("Red")

    assert len(result) == 2
    assert result[0].username == "Davey jones"
    assert result[0].is_captain is True
    assert result[1].username == "Rioter"
    assert result[1].is_captain is False

    mock_db.execute.assert_called_once()


@pytest.mark.anyio
async def test_join_team(service):
    service.user_service.update_user_from_username = AsyncMock(return_value="OK")

    result = await service.join_team("Red", "Davey jones")

    assert result == "OK"
    service.user_service.update_user_from_username.assert_called_once()

    args, _ = service.user_service.update_user_from_username.call_args
    assert args[0] == "Davey jones"
    user_update = args[1]
    assert user_update.team == "Red"
    assert user_update.team_captain is False


@pytest.mark.anyio
async def test_create_team_success(service, mock_db):
    mock_db.scalar.return_value = False

    service.user_service.update_user_from_username = AsyncMock(return_value="CREATED")

    payload = TeamCreate(team="Red")

    result = await service.create_team(payload, "Davey jones")

    assert result == "CREATED"

    service.user_service.update_user_from_username.assert_called_once()

    args, _ = service.user_service.update_user_from_username.call_args
    assert args[0] == "Davey jones"
    update = args[1]
    assert update.team == "Red"
    assert update.team_captain is True


@pytest.mark.anyio
async def test_create_team_conflict(service, mock_db):
    mock_db.scalar.return_value = True

    payload = TeamCreate(team="Red")

    with pytest.raises(HTTPException) as exc:
        await service.create_team(payload, "Davey jones")

    assert exc.value.status_code == 409
    assert "Team already exists" in exc.value.detail

    service.user_service.update_user_from_username.assert_not_called()


@pytest.mark.anyio
async def test_leave_own_team(service, mock_db):
    fake_user = [
        User(username="Davey jones", team="Red", team_captain=True),
    ]

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = fake_user
    mock_db.execute.return_value = mock_result

    result = await service.remove_from_team(
        TeamLeave(**{"team": "Red", "target": "Davey jones", "username": "Davey jones"}),
        Role.SUPER_ADMIN,
        "",
    )

    assert result is None
    service.user_service.update_user_from_username.assert_called_once()

    args, _ = service.user_service.update_user_from_username.call_args
    assert args[0] == "Davey jones"
    user_update = args[1]
    assert user_update.team is None
    assert user_update.team_captain is False


@pytest.mark.anyio
async def test_leave_team_but_wrong_team(service, mock_db):
    mock_db.scalar = AsyncMock(return_value=False)

    with pytest.raises(HTTPException) as exc:
        await service.remove_from_team(
            TeamLeave(**{"team": "Red", "target": "Davey jones", "username": "Davey jones"}),
            Role.SUPER_ADMIN,
            "",
        )

    assert exc.value.status_code == status.HTTP_409_CONFLICT
    assert exc.value.detail == "User is not a member of this team"


@pytest.mark.anyio
async def test_kick_team_as_team_captain(service, mock_db):
    fake_users = [
        User(username="Davey jones", team="Red", team_captain=True),
        User(username="Rioter", team="Red", team_captain=False),
    ]

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = fake_users
    mock_db.execute.return_value = mock_result

    result = await service.remove_from_team(
        TeamLeave(**{"team": "Red", "target": "Rioter", "username": "Davey jones"}),
        Role.TEAM_CAPTAIN,
        "Red",
    )

    assert result is None
    service.user_service.update_user_from_username.assert_called_once()

    args, _ = service.user_service.update_user_from_username.call_args
    assert args[0] == "Rioter"
    user_update = args[1]
    assert user_update.team is None
    assert user_update.team_captain is False


@pytest.mark.anyio
async def test_captain_leaves_team_promotes_first_user(service, mock_db):
    fake_users_after_captain_left = [
        User(username="AAAAA first", team="Red", team_captain=False),
        User(username="AAAAA Second", team="Red", team_captain=False),
    ]

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = fake_users_after_captain_left
    mock_db.execute.return_value = mock_result

    result = await service.remove_from_team(
        TeamLeave(**{"team": "Red", "target": "Davey jones", "username": "Davey jones"}),
        Role.TEAM_CAPTAIN,
        "Red",
    )

    assert result is None
    assert service.user_service.update_user_from_username.call_count == 2
    service.user_service.update_user_from_username.assert_any_call(
        "Davey jones", UserUpdate(**{"team": None, "team_captain": False})
    )
    service.user_service.update_user_from_username.assert_any_call(
        "AAAAA first", UserUpdate(**{"team_captain": False})
    )


@pytest.mark.anyio
async def test_kick_team_as_super_admin(service, mock_db):
    fake_users = [
        User(username="Davey jones", team="", team_captain=True),
        User(username="Rioter", team="Red", team_captain=False),
    ]

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = fake_users
    mock_db.execute.return_value = mock_result

    result = await service.remove_from_team(
        TeamLeave(**{"team": "Red", "target": "Rioter", "username": "Davey jones"}),
        Role.SUPER_ADMIN,
        "",
    )

    assert result is None
    service.user_service.update_user_from_username.assert_called_once()

    args, _ = service.user_service.update_user_from_username.call_args
    assert args[0] == "Rioter"
    user_update = args[1]
    assert user_update.team is None
    assert user_update.team_captain is False


@pytest.mark.anyio
async def test_kick_team_as_captain_of_wrong_team(service, mock_db):
    fake_users = [
        User(username="Davey jones", team="Blue", team_captain=True),
        User(username="Rioter", team="Red", team_captain=False),
    ]

    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = fake_users
    mock_db.execute.return_value = mock_result

    with pytest.raises(HTTPException) as exc:
        await service.remove_from_team(
            TeamLeave(**{"team": "Red", "target": "Rioter", "username": "Davey jones"}),
            Role.TEAM_CAPTAIN,
            "Blue",
        )

    assert exc.value.status_code == status.HTTP_403_FORBIDDEN
    assert exc.value.detail == "You cannot remove this member from its team"
