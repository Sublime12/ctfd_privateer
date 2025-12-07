from fastapi import Depends, HTTPException
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.datamodels import UserUpdate
from auth.models import User
from auth.service import UserService
from core.db import get_session
from team.datamodels import Team, TeamCreate, TeamLeave, TeamMember


async def get_team_service(session=Depends(get_session)):
    service = TeamService(session)
    return service


class TeamService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_service = UserService(db)

    async def get_all(self) -> list[Team]:
        """
        Returns the names of all teams, with the count of their members
        """
        statement = (
            select(User.team, func.count(User.username).label("count"))
            .where(User.team.isnot(None))
            .group_by(User.team)
        )
        results = await self.db.execute(statement)
        res = results.all()

        return [Team(**{"name": n, "member_count": c}) for n, c in res]

    async def get_members(self, team_name: str) -> list[TeamMember]:
        """
        Returns the name of all members of a team, with a flag to indicate who is captain
        """
        print(f"fetching team members of {team_name}")
        team_query = await self.db.execute(select(User).where(User.team == team_name))
        return [
            TeamMember(**{"username": u.username, "is_captain": u.team_captain})
            for u in team_query.scalars().all()
        ]

    async def join_team(self, team_name: str, username: str):
        """
        Allows a member to join a team. Different from create team, member is never a captain
        """
        return await self.user_service.update_user_from_username(
            username, UserUpdate(**{"team": team_name, "team_captain": False})
        )

    async def create_team(self, payload: TeamCreate, username: str):
        """
        Creates team_name for username and sets him as captain
        """
        existsQuery = select(select(User).where(User.team == payload.team).exists())
        if await self.db.scalar(existsQuery):
            raise HTTPException(status_code=409, detail="Team already exists")
        return await self.user_service.update_user_from_username(
            username, UserUpdate(**{"team": payload.team, "team_captain": True})
        )

    async def leave_team(self, payload: TeamLeave) -> None:
        existsQuery = select(
            select(User)
            .where(and_(User.team == payload.team, User.username == payload.username))
            .exists()
        )
        if await self.db.scalar(existsQuery):
            await self.user_service.update_user_from_username(
                payload.username, UserUpdate(**{"team": None, "team_captain": False})
            )
            return None

        raise HTTPException(status_code=409, detail="User is not a member of this team")
