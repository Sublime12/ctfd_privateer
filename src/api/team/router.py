from fastapi import APIRouter, Depends, HTTPException, Request, status

from auth.acl import Action, CoarseRole, Role
from auth.datamodels import MeOut
from auth.decorators import with_acl
from auth.dependencies import (
    authorize,
    get_user_role,
    get_user_team,
    get_user_username,
)
from auth.service import UserService, get_user_service
from setting.decorator import require_setting
from setting.dependencies import check_required_setting
from setup.models.enums import CTFMode
from team.datamodels import TeamCreate, TeamLeave
from team.service import TeamService, get_team_service

ACL = {
    CoarseRole.USER: [Action.READ],
    CoarseRole.ADMIN: [Action.READ, Action.WRITE, Action.DELETE],
    "coarse": True,
}
router = APIRouter(
    prefix="/teams", dependencies=[Depends(authorize), Depends(check_required_setting)]
)
TEAMS_DISABLED_ERROR = "Teams are disabled"


@router.get("/", status_code=status.HTTP_200_OK)
@with_acl(ACL)
@require_setting("mode", CTFMode.TEAMS, TEAMS_DISABLED_ERROR)
async def list_teams(service: TeamService = Depends(get_team_service)):
    return await service.get_all()


@router.post("/", response_model=MeOut, status_code=status.HTTP_201_CREATED)
@with_acl({CoarseRole.USER: [Action.WRITE], CoarseRole.ADMIN: [], "coarse": True})
@require_setting("mode", CTFMode.TEAMS, TEAMS_DISABLED_ERROR)
async def create_team(
    payload: TeamCreate,
    request: Request,
    service: TeamService = Depends(get_team_service),
    username: str = Depends(get_user_username),
):
    user = await service.create_team(payload, username)
    return MeOut.model_validate(user)


@router.get("/{team_name}", status_code=status.HTTP_200_OK)
@with_acl(ACL)
@require_setting("mode", CTFMode.TEAMS, TEAMS_DISABLED_ERROR)
async def team_members(
    request: Request,
    team_name: str,
    user_team: str = Depends(get_user_team),
    role: str = Depends(get_user_role),
    service: TeamService = Depends(get_team_service),
    user_service: UserService = Depends(get_user_service),
    username: str = Depends(get_user_username),
):
    current_user = await user_service.with_user_from_username(username, False)
    if role != Role.SUPER_ADMIN and team_name != current_user.team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="no such team")
    return await service.get_members(team_name)


@router.put("/{team_name}", status_code=status.HTTP_200_OK)
@with_acl({CoarseRole.USER: [Action.WRITE], CoarseRole.ADMIN: [], "coarse": True})
@require_setting("mode", CTFMode.TEAMS, TEAMS_DISABLED_ERROR)
async def join_team(
    team_name: str, request: Request, service: TeamService = Depends(get_team_service)
):
    results = await service.join_team(team_name, request.state.session.get("username"))
    request.state.session["team"] = team_name
    return results


@router.put("/{team_name}/leave", status_code=status.HTTP_204_NO_CONTENT)
@with_acl({CoarseRole.USER: [Action.WRITE], CoarseRole.ADMIN: [], "coarse": True})
@require_setting("mode", CTFMode.TEAMS, TEAMS_DISABLED_ERROR)
async def leave_team(
    team_name: str,
    request: Request,
    service: TeamService = Depends(get_team_service),
    role: str = Depends(get_user_role),
    username: str = Depends(get_user_username),
    user_team: str = Depends(get_user_team),
):
    await service.remove_from_team(
        TeamLeave(**{"team": team_name, "target": username, "username": username}),
        role,
        user_team,
    )
    request.state.session["team"] = None


@router.put("/{team_name}/kick/{kicked_user}", status_code=status.HTTP_204_NO_CONTENT)
@with_acl(
    {
        Role.TEAM_CAPTAIN: [Action.WRITE],
        Role.USER: [Action.WRITE],
        Role.ADMIN: [Action.WRITE],
    }
)
@require_setting("mode", CTFMode.TEAMS, TEAMS_DISABLED_ERROR)
async def kick_from_team(
    kicked_user: str,
    team_name: str,
    request: Request,
    service: TeamService = Depends(get_team_service),
    role: str = Depends(get_user_role),
    username: str = Depends(get_user_username),
    user_team: str = Depends(get_user_team),
):
    # PROBLEM FOR FUTURE ME => Kicking a user from the team needs to clean their session
    await service.remove_from_team(
        TeamLeave(**{"team": team_name, "target": kicked_user, "username": username}),
        role,
        user_team,
    )
