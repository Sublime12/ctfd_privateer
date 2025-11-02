from datetime import datetime

from pydantic import BaseModel, field_validator
from pydantic import Field as PydField

# Tag constraints
TAG_MAX_LENGTH = 30
TAGS_MAX = 10


class Challenge(BaseModel):
    id: int = (PydField(...),)
    name: str = (PydField("", max_length=100),)
    description: str | None = (PydField(None, max_length=2000),)
    created_at: datetime = (PydField(...),)
    updatedat: datetime | None = PydField(None)
    tags: list[str] = PydField(default_factory=list)
    flag: str = PydField(..., min_length=1, max_length=200)


class ChallengeCreate(BaseModel):
    name: str = PydField(..., min_length=1)
    description: str | None = PydField(None, max_length=2000)
    tags: list[str] = PydField(default_factory=list)
    points: int = PydField(0, ge=0, le=10000)
    flag: str = PydField(..., min_length=1, max_length=200)

    @field_validator("tags")
    def _validate_tags(cls, v: list[str]) -> list[str]:
        cleaned_tags = []
        for raw in v:
            if not isinstance(raw, str):
                raise ValueError("each tag must be a string")
            tag = raw.strip()
            if not tag:
                raise ValueError("tags must be non-empty strings")
            if len(tag) > TAG_MAX_LENGTH:
                raise ValueError(f"each tag must be at most {TAG_MAX_LENGTH} characters")
            cleaned_tags.append(tag)

        if len(cleaned_tags) > TAGS_MAX:
            raise ValueError(f"no more than {TAGS_MAX} tags are allowed")
        if len(set(cleaned_tags)) != len(cleaned_tags):
            raise ValueError("duplicate tags are not allowed")

        return cleaned_tags


class ChallengeUpdate(BaseModel):
    name: str | None = None
    description: str | None = PydField(None, max_length=2000)
    tags: list[str] | None = None
    points: int | None = PydField(None, ge=0, le=10000)
    flag: str | None = PydField(None, min_length=1, max_length=200)
    visible: bool | None = None

    @field_validator("tags")
    def _validate_tags_update(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v

        cleaned_tags = []
        for raw in v:
            if not isinstance(raw, str):
                raise ValueError("each tag must be a string")
            tag = raw.strip()
            if not tag:
                raise ValueError("tags must be non-empty strings")
            if len(tag) > TAG_MAX_LENGTH:
                raise ValueError(f"each tag must be at most {TAG_MAX_LENGTH} characters")
            cleaned_tags.append(tag)

        if len(cleaned_tags) > TAGS_MAX:
            raise ValueError(f"no more than {TAGS_MAX} tags are allowed")
        if len(set(cleaned_tags)) != len(cleaned_tags):
            raise ValueError("duplicate tags are not allowed")

        return cleaned_tags
