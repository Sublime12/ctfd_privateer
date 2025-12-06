from fastapi import Depends, HTTPException, status
from sqlalchemy import and_, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from auth.acl import Role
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

    async def remove_from_team(self, payload: TeamLeave, user_role: str, caller_team: str):
        """
        Removes a member from a team. Used either to leave the team or from the captain
        or super admin.

        Captains have an extra check that they are captain of the team they are trying to mutate.
        SA can mutate any team. Raises a 403 otherwise.

        Will always remove the captain flag, thus if the current user is captain and the team still
        has members the first member will be promoted, ordered by username ASC for determinism.
        """
        if (
            payload.target != payload.username
            and user_role not in set(Role.SUPER_ADMIN, Role.TEAM_CAPTAIN)
            and payload.team != caller_team
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot remove this member from its team",
            )

        exists_query = select(
            select(User)
            .where(User.team == payload.team and User.username == payload.target)
            .exists()
        )

        if await self.db.scalar(exists_query):
            await self.user_service.update_user_from_username(
                payload.username, UserUpdate(**{"team": None, "team_captain": False})
            )

            need_captain_query = select(User).where(User.team == payload.team)
            query_results = await self.db.execute(need_captain_query)
            left_over_members = query_results.scalars().all()
            if len(left_over_members) > 0:
                captain = next((cap for cap in left_over_members if cap.team_captain), None)
                if captain is None:
                    new_cap_statement = (
                        update(User)
                        .where(User.id == left_over_members[0].id)
                        .values(team_captain=True)
                    )
                    await self.db.execute(new_cap_statement)
                    await self.db.commit()
            return None

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="User is not a member of this team"
        )
