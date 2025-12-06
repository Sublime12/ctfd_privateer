from pydantic import BaseModel, ConfigDict


class Team(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str
    member_count: int


class TeamMember(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    username: str
    is_captain: bool


class TeamCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    team: str | None = None


class TeamLeave(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    team: str
    target: str
    username: str
