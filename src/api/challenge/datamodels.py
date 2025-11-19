from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

TAG_MAX_LENGTH = 30
TAGS_MAX = 10


class ChallengeCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(..., min_length=1)
    description: str | None = Field(None, max_length=2000)
    tags: list[str] = Field(default_factory=list)
    points: int = Field(0, ge=0, le=10000)
    flag: str = Field(..., min_length=1, max_length=200)
    max_submissions: int = Field(0, ge=0)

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
    model_config = ConfigDict(from_attributes=True)
    name: str | None = None
    description: str | None = Field(None, max_length=2000)
    tags: list[str] | None = None
    points: int | None = Field(None, ge=0, le=10000)
    flag: str | None = Field(None, min_length=1, max_length=200)
    max_submissions: int | None = Field(None, ge=0)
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


class Challenge(ChallengeCreate):
    model_config = ConfigDict(from_attributes=True)
    name: str | None = None
    description: str | None = Field(None, max_length=2000)
    tags: list[str] | None = None
    points: int | None = Field(None, ge=0, le=10000)
    flag: str | None = Field(None, min_length=1, max_length=200)
    visible: bool | None = None
    id: int
    created_at: datetime
    updated_at: datetime | None = None
    max_submissions: int | None = None

    @field_validator("flag", mode="after")
    def _hide_flag_for_non_admins(cls, v: str | None, info: ValidationInfo) -> str | None:
        ctx = getattr(info, "context", None) or {}
        considered_admin = bool(ctx.get("considered_admin"))
        if not considered_admin:
            return None
        return v


class ChallengeFileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_name: str
    content_type: str | None = None
    size: int | None = None
<<<<<<< HEAD
    created_at: datetime
=======
    created_at: datetime
>>>>>>> 2d35aea (feat(upload): add full challenge file upload support via API)
