from datetime import datetime

from pydantic import BaseModel, ConfigDict

from submission.models.submission import Submission


class SubmissionStatus(BaseModel):
    challenge_id: int | None
    user_id: int | None
    flag: str | None
    is_valid: bool | None
    tries_used: int | None
    max_submissions: int | None

    @staticmethod
    def from_submission(
        submission: Submission, tries_used: int | None = None, max_submissions: int | None = None
    ):
        return SubmissionStatus(
            challenge_id=submission.id,
            user_id=submission.user_id,
            flag=submission.flag,
            is_valid=submission.has_succeeded,
            tries_used=tries_used,
            max_submissions=max_submissions,
        )


class SubmissionRequest(BaseModel):
    flag: str


class UserWithPoints(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    affiliation: str
    total_points: int
    team: str | None = None


class TimelinePoint(BaseModel):
    time: datetime
    points: int


class UserTimeline(BaseModel):
    user_id: int
    username: str
    timeline: list[TimelinePoint]


UserTimelineList = list[UserTimeline]


class Message(BaseModel):
    message: str
