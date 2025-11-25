from fastapi import APIRouter, Depends, Request, status

from auth.acl import Action
from auth.datamodels import MeOut
from auth.decorators import with_acl
from auth.dependencies import authorize
from team.service import TeamService, get_team_service
from team.datamodels import TeamCreate

ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}
router = APIRouter(prefix="/teams", dependencies=[Depends(authorize)])


@router.get("/")
@with_acl(ACL)
async def list_teams(service: TeamService = Depends(get_team_service)):
    return await service.get_all()


@router.post("/", response_model=MeOut)
@with_acl({"user": [Action.WRITE], "admin": []})
async def create_team(
    payload: TeamCreate, request: Request, service: TeamService = Depends(get_team_service)
):
    user = await service.create_team(payload, request.state.session.get("username"))
    return MeOut.model_validate(user)


@router.get("/{team_name}", status_code=status.HTTP_200_OK)
@with_acl(ACL)
async def team(team_name: str, request: Request, service: TeamService = Depends(get_team_service)):
    # if team_name != request.state.session.get("team"):
    #    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="no such team")
    return await service.get_members(team_name)
