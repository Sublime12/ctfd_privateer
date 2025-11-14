
from fastapi import APIRouter, Depends, HTTPException, Request, status

from auth.acl import Action
from auth.decorators import with_acl
from auth.dependencies import authorize
from team.service import TeamService, get_team_service

ACL = {"user": [Action.READ], "admin": [Action.READ, Action.WRITE, Action.DELETE]}
router = APIRouter(prefix="/teams", dependencies=[Depends(authorize)])


@router.get("/")
@with_acl(ACL)
async def list_teams(service: TeamService = Depends(get_team_service)):
    return await service.get_all()


@router.get("/{team_name}", status_code=status.HTTP_200_OK)
@with_acl(ACL)
async def team(team_name: str, request: Request, service: TeamService = Depends(get_team_service)):
    if team_name != request.state.session.get("username"):
        raise HTTPException(status=status.HTTP_404_NOT_FOUND, detail="no such team")
    return await service.get_members(request.state.session.get("username"))
