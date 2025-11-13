from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from challenge.service import ChallengeService
from submission.models.submission import Submission


class SubmissionService:
    def __init__(self, db: AsyncSession):
        self.db = db

        print("db type: ", type(db))
        print("db type: ", type(db))
        print("db type: ", type(db))
        print("db type: ", type(db))
        self.chal_service = ChallengeService(db)

    async def create(
        self,
        challenge_id: int,
        user_id: int,
        flag: str,
        has_succeeded: bool | None,
    ) -> Submission:
        challenge = await self.chal_service.get_challenge(cid=challenge_id)
        assert challenge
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
        return submission

    async def get_latest(self, challenge_id: int, user_id: int) -> Submission | None:
        result = await self.db.execute(
            select(Submission)
            .where(Submission.user_id == user_id, Submission.challenge_id == challenge_id)
            .order_by(desc(Submission.submitted_at))
            .limit(1)
        )
        return result.scalars().first()
