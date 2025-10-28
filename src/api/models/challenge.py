from datetime import datetime

from pydantic import BaseModel, Field, field_validator

# Tag constraints
TAG_MAX_LENGTH = 30
TAGS_MAX = 10


class ChallengeCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str | None = Field(None, max_length=2000)
    tags: list[str] = Field(default_factory=list)
    points: int = Field(0, ge=0, le=10000)
    flag: str = Field(..., min_length=1, max_length=200)

    @field_validator("tags", each_item=True)
    def _tag_item_valid(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("each tag must be a string")
        t = v.strip()
        if not t:
            raise ValueError("tags must be non-empty strings")
        if len(t) > TAG_MAX_LENGTH:
            raise ValueError(f"each tag must be at most {TAG_MAX_LENGTH} characters")
        return t

    @field_validator("tags")
    def _tags_unique_and_limit(cls, v: list[str]) -> list[str]:
        if len(v) > TAGS_MAX:
            raise ValueError(f"no more than {TAGS_MAX} tags are allowed")
        if len(set(v)) != len(v):
            raise ValueError("duplicate tags are not allowed")
        return v


class ChallengeUpdate(BaseModel):
    title: str | None = None
    description: str | None = Field(None, max_length=2000)
    tags: list[str] | None = None
    points: int | None = Field(None, ge=0, le=10000)
    flag: str | None = Field(None, min_length=1, max_length=200)
    visible: bool | None = None

    @field_validator("tags", each_item=True)
    def _tag_item_valid_update(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("each tag must be a string")
        t = v.strip()
        if not t:
            raise ValueError("tags must be non-empty strings")
        if len(t) > TAG_MAX_LENGTH:
            raise ValueError(f"each tag must be at most {TAG_MAX_LENGTH} characters")
        return t

    @field_validator("tags")
    def _tags_unique_and_limit_update(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        if len(v) > TAGS_MAX:
            raise ValueError(f"no more than {TAGS_MAX} tags are allowed")
        if len(set(v)) != len(v):
            raise ValueError("duplicate tags are not allowed")
        return v


class Challenge(ChallengeCreate):
    id: int
    visible: bool = True
    created_at: datetime
    updated_at: datetime | None = None

    class Config:
        orm_mode = True
