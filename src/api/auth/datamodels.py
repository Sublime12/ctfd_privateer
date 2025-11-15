from pydantic import BaseModel, ConfigDict


class TeamCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    team_name: str | None = None


class UserUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    team: str | None = None
    team_captain: bool | None = None
    administrator: bool | None = None


class MeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    username: str
    administrator: bool | None = None
    affiliation: str
    team: str | None
    team_captain: bool
