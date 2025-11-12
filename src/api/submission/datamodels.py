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


#    def __init__(self):
#        self.challenge_id = None
#        self.user_id = None
#        self.flag = None
#        self.is_valid = None


class SubmissionRequest(BaseModel):
    # id: int
    flag: str
