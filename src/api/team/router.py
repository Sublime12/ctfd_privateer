from fastapi import APIRouter, Depends, Request, status, HTTPException

from auth.acl import Action
from auth.datamodels import MeOut
from auth.decorators import with_acl
from auth.dependencies import authorize, get_user_role, get_user_team, get_user_username
from team.datamodels import TeamCreate
from team.service import TeamService, get_team_service

ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}
router = APIRouter(prefix="/teams", dependencies=[Depends(authorize)])


@router.get("/", status_code=status.HTTP_200_OK)
@with_acl(ACL)
async def list_teams(service: TeamService = Depends(get_team_service)):
    return await service.get_all()


@router.post("/", response_model=MeOut, status_code=status.HTTP_201_CREATED)
@with_acl({"user": [Action.WRITE], "admin": []})
async def create_team(
    payload: TeamCreate,
    request: Request,
    service: TeamService = Depends(get_team_service),
    username: str = Depends(get_user_username),
):
    user = await service.create_team(payload, username)
    request.state.session["team"] = team_name
    return MeOut.model_validate(user)


@router.get("/{team_name}", status_code=status.HTTP_200_OK)
@with_acl(ACL)
async def team(
    request: Request,
    team_name: str,
    user_team: str = Depends(get_user_team),
    role: str = Depends(get_user_role),
    service: TeamService = Depends(get_team_service),
):
    if role != "sa" and team_name != user_team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="no such team")
    return await service.get_members(team_name)


@router.put("/{team_name}", status_code=status.HTTP_200_OK)
@with_acl({"user": [Action.WRITE], "admin": []})
async def join_team(
    team_name: str, request: Request, service: TeamService = Depends(get_team_service)
):
    results = await service.join_team(team_name, request.state.session.get("username"))
    request.state.session["team"] = team_name
    return results
