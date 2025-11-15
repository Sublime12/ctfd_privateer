from fastapi import Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.datamodels import TeamCreate, UserUpdate
from auth.models import User
from auth.service import UserService
from core.db import get_session
from team.datamodels import Team, TeamMember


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
        results = await self.db.query(User.team, func.count(User.username)).group_by(User.team)

        return [Team(**{"username": n, "member_count": c}) for n, c in results.all()]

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

    async def create_team(self, payload: TeamCreate, username: str):
        """
        Creates team_name for username and sets him as captain
        """
        return await self.user_service.update_user_from_username(
            username, UserUpdate(**{"team": payload.team_name, "team_captain": True})
        )
