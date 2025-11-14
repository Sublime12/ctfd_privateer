
from pydantic import BaseModel, ConfigDict


class UserUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    team: str | None = None
    team_captain: bool | None = None
    administrator: bool | None = None
