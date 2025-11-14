from pydantic import BaseModel

from submission.models.submission import Submission


class SubmissionStatus(BaseModel):
    challenge_id: int | None
    user_id: int | None
    flag: str | None
    is_valid: bool | None

    @staticmethod
    def from_submission(submission: Submission):
        return SubmissionStatus(
            challenge_id=submission.id,
            user_id=submission.user_id,
            flag=submission.flag,
            is_valid=submission.has_succeeded,
        )


class SubmissionRequest(BaseModel):
    flag: str


class UserWithPoints(BaseModel):
    id: int
    username: str
    affiliation: str
    total_points: int

    class Config:
        from_attributes = True
