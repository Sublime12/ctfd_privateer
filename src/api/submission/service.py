import logging
from collections.abc import Sequence
from typing import Any

from fastapi import HTTPException
from sqlalchemy import asc, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.models.user import User
from challenge.models.challenge import Challenge
from challenge.service import ChallengeService
from notifications.broadcaster import manager as notifications_manager
from submission.datamodels import SubmissionStatus, UserTimeline, UserWithPoints
from submission.models.discord_message import Message
from submission.models.submission import Submission


class MessageService:
    def __init__(
        self,
        db: AsyncSession,
    ):
        self.db = db

    async def get_messages(self, n: int) -> list[Message]:
        stmt = select(Message).order_by(Message.id.desc()).limit(n)

        result = await self.db.scalars(stmt)
        return list(result)

    async def create(self, message: Message) -> Message:
        self.db.add(message)
        await self.db.commit()
        return message


class SubmissionService:
    def __init__(self, db: AsyncSession, chal_service: ChallengeService | None = None):
        self.db = db
        self.chal_service = chal_service or ChallengeService(db)
        self.logger = logging.getLogger("uvicorn")

    def solved_subquery(self, *select_columns, **query_args):
        team_name = query_args.get("team_name")
        user_id = query_args.get("user_id")

        stmt = select(*select_columns).select_from(Submission)
        stmt = stmt.where(Submission.has_succeeded.is_(True))

        if team_name is not None:
            stmt = stmt.join(User, Submission.user_id == User.id)
            stmt = stmt.where(User.team == team_name)
        elif user_id is not None:
            stmt = stmt.where(Submission.user_id == user_id)

        return stmt.group_by(Submission.challenge_id).subquery()

    async def create(
        self,
        challenge_id: int,
        user_id: int,
        flag: str,
        has_succeeded: bool | None,
        username: str | None = None,
    ) -> Submission:
        challenge = await self.chal_service.get_challenge(cid=challenge_id, with_flag=True)
        assert challenge

        max_subs = challenge.max_submissions or 0
        if max_subs > 0:
            attempts = await self.get_attempts_count(challenge_id=challenge_id, user_id=user_id)
            if attempts >= max_subs:
                raise HTTPException(status_code=403, detail="Max submissions reached")

        if not has_succeeded:
            has_succeeded = flag == challenge.flag

        submission: Submission = Submission()
        submission.user_id = user_id
        submission.challenge_id = challenge_id
        submission.flag = flag
        submission.has_succeeded = has_succeeded

        self.db.add(submission)
        await self.db.commit()
        assert submission

        username_to_use, team_name = await self._gather_user_info(submission, username)
        challenge_name = self._get_challenge_name(challenge)
        payload = self._build_payload(submission, username_to_use, team_name, challenge_name)

        try:
            await notifications_manager.broadcast(payload)
        except Exception as exc:
            self.logger.exception("Failed to broadcast submission notification: %s", exc)

        return submission

    async def _gather_user_info(
        self, submission: Submission, username: str | None
    ) -> tuple[str | None, str | None]:
        """Return (username_to_use, team_name). Exceptions are logged and swallowed."""
        username_to_use = username
        team_name = None
        try:
            user_obj = await self.db.get(User, submission.user_id)
            if user_obj is not None:
                if username_to_use is None:
                    username_to_use = getattr(user_obj, "username", None)
                team_name = getattr(user_obj, "team", None)
        except Exception as exc:
            self.logger.debug("Failed to lookup user for notification: %s", exc, exc_info=True)

        return username_to_use, team_name

    def _get_challenge_name(self, challenge: Challenge) -> str | None:
        return getattr(challenge, "name", None)

    def _build_payload(
        self,
        submission: Submission,
        username_to_use: str | None,
        team_name: str | None,
        challenge_name: str | None,
    ) -> dict:
        payload = {"challenge_id": submission.challenge_id, "user_id": submission.user_id}
        if submission.has_succeeded:
            payload["type"] = "solve"
            if username_to_use:
                payload["username"] = username_to_use
            if challenge_name:
                payload["challenge_name"] = challenge_name
            if team_name:
                payload["team"] = team_name
        else:
            payload["type"] = "attempt"
            payload["flag_attempt"] = submission.flag
            if username_to_use:
                payload["username"] = username_to_use
            if challenge_name:
                payload["challenge_name"] = challenge_name
            if team_name:
                payload["team"] = team_name

        return payload

    async def get_solve_count(self, challenge_id: int) -> int:
        stmt = select(func.count(func.distinct(Submission.user_id))).where(
            Submission.challenge_id == challenge_id,
            Submission.has_succeeded.is_(True),
        )
        result = await self.db.execute(stmt)
        return int(result.scalar_one())

    async def get_latest(self, challenge_id: int, user_id: int) -> Submission | None:
        result = await self.db.execute(
            select(Submission)
            .where(Submission.user_id == user_id, Submission.challenge_id == challenge_id)
            .order_by(desc(Submission.submitted_at))
            .limit(1)
        )
        return result.scalars().first()

    async def get_latest_with_limits(
        self, challenge_id: int, user_id: int
    ) -> SubmissionStatus | None:
        """
        Return the latest submission together with tries_used and max_submissions.

        This centralizes the logic of fetching the latest submission, counting
        attempts and resolving the challenge's `max_submissions` so callers
        can rely on one method instead of repeating the steps.
        """

        latest = await self.get_latest(challenge_id=challenge_id, user_id=user_id)
        if latest is None:
            return None

        tries = await self.get_attempts_count(challenge_id=challenge_id, user_id=user_id)
        challenge = await self.chal_service.get_challenge(cid=challenge_id, with_flag=True)
        max_subs = challenge.max_submissions if challenge else None

        return SubmissionStatus.from_submission(latest, tries_used=tries, max_submissions=max_subs)

    async def get_attempts_count(self, challenge_id: int, user_id: int) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Submission)
            .where(Submission.user_id == user_id, Submission.challenge_id == challenge_id)
        )
        count = result.scalar_one()
        return int(count)

    async def get_user_points(self, user_id: int) -> int:
        """
        Sum the points of all challenges that the user has successfully solved.
        Each challenge is counted at most once.
        """

        solved_challenges_subq = self.solved_subquery(Submission.challenge_id, user_id=user_id)

        result = await self.db.execute(
            select(func.coalesce(func.sum(Challenge.points), 0))
            .select_from(Challenge)
            .join(solved_challenges_subq, solved_challenges_subq.c.challenge_id == Challenge.id)
        )
        total_points: int = result.scalar_one()
        return total_points

    async def get_user_solved_challenges(self, user_id: int) -> Sequence[Challenge]:
        solved_challenges_subq = self.solved_subquery(Submission.challenge_id, user_id=user_id)

        result = await self.db.execute(
            select(Challenge).join(
                solved_challenges_subq, solved_challenges_subq.c.challenge_id == Challenge.id
            )
        )
        return result.scalars().all()

    async def get_user_solves(self, user_id: int):
        """
        Return all challenges the user has solved, with the first solve time.
        """

        subq = self.solved_subquery(
            Submission.challenge_id,
            func.min(Submission.submitted_at).label("solved_at"),
            user_id=user_id,
        )

        result = await self.db.execute(
            select(Challenge, subq.c.solved_at).join(subq, subq.c.challenge_id == Challenge.id)
        )

        rows = result.all()
        return rows

    async def get_user_total_points(self, user_id: int) -> int:
        """
        Sum the points of all challenges the user has solved.
        Each challenge is counted at most once.
        """

        solved_challenges_subq = self.solved_subquery(Submission.challenge_id, user_id=user_id)

        result = await self.db.execute(
            select(func.coalesce(func.sum(Challenge.points), 0))
            .select_from(Challenge)
            .join(
                solved_challenges_subq,
                solved_challenges_subq.c.challenge_id == Challenge.id,
            )
        )

        total_points: int = result.scalar_one()
        return total_points

    async def get_user_attempt_totals(self, user_id: int) -> dict[str, int]:
        """
        Count total submissions that were solves vs fails for this user.
        """

        result = await self.db.execute(
            select(Submission.has_succeeded, func.count().label("total"))
            .where(Submission.user_id == user_id)
            .group_by(Submission.has_succeeded)
        )
        rows = result.all()

        totals = {"solve": 0, "fail": 0}
        for has_succeeded, total in rows:
            if has_succeeded:
                totals["solve"] = total
            else:
                totals["fail"] = total

        return totals

    async def get_user_rank(self, user_id: int) -> int | None:
        """
        Return the (1-based) rank of the user in the global leaderboard.
        Ordering:
        - More points is better
        - If points are equal, the user who reached that score earlier
          (earlier last-solve time) is ranked higher.
        """

        solved_subq = (
            select(
                Submission.user_id,
                Submission.challenge_id,
                func.min(Submission.submitted_at).label("solved_at"),
            )
            .where(Submission.has_succeeded.is_(True))
            .group_by(Submission.user_id, Submission.challenge_id)
            .subquery("solved")
        )

        user_scores_subq = (
            select(
                solved_subq.c.user_id,
                func.sum(Challenge.points).label("points"),
                func.max(solved_subq.c.solved_at).label("completed_at"),
            )
            .join(Challenge, Challenge.id == solved_subq.c.challenge_id)
            .group_by(solved_subq.c.user_id)
            .subquery("user_scores")
        )

        ranked_subq = select(
            user_scores_subq.c.user_id,
            user_scores_subq.c.points,
            user_scores_subq.c.completed_at,
            func.dense_rank()
            .over(
                order_by=(
                    desc(user_scores_subq.c.points),
                    asc(user_scores_subq.c.completed_at),
                )
            )
            .label("rank"),
        ).subquery("ranked_users")

        result = await self.db.execute(
            select(ranked_subq.c.rank).where(ranked_subq.c.user_id == user_id)
        )
        rank = result.scalar_one_or_none()
        return rank

    async def get_user_score_timeline(self, user_id: int) -> list[dict[str, Any]]:
        """
        Return the cumulative score over time for this user.
        One point update per *first successful solve* of a challenge.
        """

        solved_subq = self.solved_subquery(
            Submission.challenge_id,
            func.min(Submission.submitted_at).label("solved_at"),
            user_id=user_id,
        )

        result = await self.db.execute(
            select(
                solved_subq.c.solved_at,
                Challenge.points,
            )
            .join(Challenge, Challenge.id == solved_subq.c.challenge_id)
            .order_by(solved_subq.c.solved_at)
        )

        rows = result.all()

        timeline: list[dict[str, Any]] = []
        total_points = 0

        for solved_at, points in rows:
            total_points += points
            timeline.append(
                {
                    "time": solved_at.isoformat(),
                    "points": total_points,
                }
            )

        return timeline

    async def get_all_users_score_timelines(self) -> list[UserTimeline]:
        """
        Return cumulative score timelines for all users.
        """

        solved_subq = (
            select(
                Submission.user_id,
                Submission.challenge_id,
                func.min(Submission.submitted_at).label("solved_at"),
            )
            .where(Submission.has_succeeded.is_(True))
            .group_by(Submission.user_id, Submission.challenge_id)
            .subquery("solved")
        )

        stmt = (
            select(
                solved_subq.c.user_id,
                User.username,
                solved_subq.c.solved_at,
                Challenge.points,
            )
            .join(Challenge, Challenge.id == solved_subq.c.challenge_id)
            .join(User, User.id == solved_subq.c.user_id)
            .order_by(solved_subq.c.user_id, solved_subq.c.solved_at)
        )

        result = await self.db.execute(stmt)
        rows = result.all()

        timelines: dict[int, dict[str, Any]] = {}

        for user_id, username, solved_at, points in rows:
            uid = int(user_id)
            if uid not in timelines:
                timelines[uid] = {"user_id": uid, "username": username, "timeline": [], "_total": 0}
            timelines[uid]["_total"] += int(points)
            timelines[uid]["timeline"].append(
                {"time": solved_at.isoformat(), "points": timelines[uid]["_total"]}
            )

        out: list[dict[str, Any]] = []
        for entry in timelines.values():
            entry.pop("_total", None)
            out.append(entry)

        out.sort(key=lambda e: e["user_id"])

        return [UserTimeline.model_validate(o) for o in out]

    async def get_team_total_points(self, team_name: str) -> int:
        """
        Sum the points of all challenges for all users of a team.
        Each challenge is counted at most once.
        """

        solved_challenges_subq = self.solved_subquery(Submission.challenge_id, team_name=team_name)

        result = await self.db.execute(
            select(func.coalesce(func.sum(Challenge.points), 0))
            .select_from(Challenge)
            .join(solved_challenges_subq, solved_challenges_subq.c.challenge_id == Challenge.id)
        )
        total_points: int = result.scalar_one()
        return total_points

    async def get_team_solves(self, team_name: str):
        """
        Return all challenges the team has solved, with the first solve time.
        """

        subq = self.solved_subquery(
            Submission.challenge_id,
            func.min(Submission.submitted_at).label("solved_at"),
            team_name=team_name,
        )

        result = await self.db.execute(
            select(Challenge, subq.c.solved_at).join(subq, subq.c.challenge_id == Challenge.id)
        )

        rows = result.all()
        return rows

    async def get_team_attempt_totals(self, team_name: str) -> dict[str, int]:
        """
        Count total submissions that were solves vs fails for this team.
        """

        solved_distinct_subq = (
            select(func.count(func.distinct(Submission.challenge_id)).label("solves"))
            .select_from(Submission)
            .join(User, Submission.user_id == User.id)
            .where(
                User.team == team_name,
                Submission.has_succeeded.is_(True),
            )
        ).scalar_subquery()

        fails_subq = (
            select(func.count().label("fails"))
            .select_from(Submission)
            .join(User, Submission.user_id == User.id)
            .where(
                User.team == team_name,
                Submission.has_succeeded.is_(False),
            )
        ).scalar_subquery()

        result = await self.db.execute(
            select(solved_distinct_subq.label("solves"), fails_subq.label("fails"))
        )

        solves, fails = result.one()

        return {"solve": solves, "fail": fails}

    async def get_team_rank(self, team_name: str) -> int | None:
        """
        Return the (1-based) rank of the team in the global leaderboard.
        Ordering:
        - More points is better
        - If points are equal, the team who reached that score earlier
          (earlier last-solve time) is ranked higher.
        """

        rank_query = (
            select(
                func.dense_rank()
                .over(
                    order_by=(
                        desc(func.sum(Challenge.points)),
                        asc(func.max(Submission.submitted_at)),
                    )
                )
                .label("rank")
            )
            .select_from(User)
            .join(Submission, Submission.user_id == User.id)
            .join(Challenge, Challenge.id == Submission.challenge_id)
            .where(
                Submission.has_succeeded.is_(True),
                User.team.is_not(None),
            )
            .group_by(User.team)
            .having(User.team == team_name)
        )

        print(f"fetching rank for team {team_name}")

        result = await self.db.execute(rank_query)
        rank = result.scalar_one_or_none()
        return rank

    async def get_team_score_timeline(self, team_name: str) -> list[dict[str, Any]]:
        """
        Return the cumulative score over time for this user.
        One point update per *first successful solve* of a challenge.
        """

        solved_subq = self.solved_subquery(
            Submission.challenge_id,
            func.min(Submission.submitted_at).label("solved_at"),
            team_name=team_name,
        )

        result = await self.db.execute(
            select(
                solved_subq.c.solved_at,
                Challenge.points,
            )
            .join(Challenge, Challenge.id == solved_subq.c.challenge_id)
            .order_by(solved_subq.c.solved_at)
        )

        rows = result.all()

        timeline: list[dict[str, Any]] = []
        total_points = 0

        for solved_at, points in rows:
            total_points += points
            timeline.append(
                {
                    "time": solved_at.isoformat(),
                    "points": total_points,
                }
            )

        return timeline

    async def get_users_with_points(self) -> Sequence[UserWithPoints]:
        """
        Return all users with their total points summed from solved challenges.
        Users with zero points are included.
        """

        solved_challenges_subq = (
            select(Submission.user_id, Submission.challenge_id)
            .where(Submission.has_succeeded.is_(True))
            .group_by(Submission.user_id, Submission.challenge_id)
            .subquery("solved_challenges")
        )

        result = await self.db.execute(
            select(
                User.username,
                User.affiliation,
                User.team,
                User.id,
                func.coalesce(func.sum(Challenge.points), 0).label("total_points"),
            )
            .select_from(User)
            .outerjoin(solved_challenges_subq, User.id == solved_challenges_subq.c.user_id)
            .outerjoin(Challenge, Challenge.id == solved_challenges_subq.c.challenge_id)
            .group_by(User.id, User.username, User.affiliation, User.team)
            .order_by(desc(func.coalesce(func.sum(Challenge.points), 0)))
        )

        rows = result.all()
        return [UserWithPoints.model_validate(row) for row in rows]
