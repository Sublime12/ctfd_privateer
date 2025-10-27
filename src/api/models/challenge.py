from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ChallengeCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = Field(None, max_length=2000)
    tags: List[str] = Field(default_factory=list)
    points: int = Field(0, ge=0, le=10000)
    flag: str = Field(..., min_length=1, max_length=200)

    @field_validator("tags", each_item=True)
    def _tag_item_valid(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("each tag must be a string")
        t = v.strip()
        if not t:
            raise ValueError("tags must be non-empty strings")
        if len(t) > 30:
            raise ValueError("each tag must be at most 30 characters")
        return t

    @field_validator("tags")
    def _tags_unique_and_limit(cls, v: List[str]) -> List[str]:
        if len(v) > 10:
            raise ValueError("no more than 10 tags are allowed")
        if len(set(v)) != len(v):
            raise ValueError("duplicate tags are not allowed")
        return v


class ChallengeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = Field(None, max_length=2000)
    tags: Optional[List[str]] = None
    points: Optional[int] = Field(None, ge=0, le=10000)
    flag: Optional[str] = Field(None, min_length=1, max_length=200)
    visible: Optional[bool] = None

    @field_validator("tags", each_item=True)
    def _tag_item_valid_update(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("each tag must be a string")
        t = v.strip()
        if not t:
            raise ValueError("tags must be non-empty strings")
        if len(t) > 30:
            raise ValueError("each tag must be at most 30 characters")
        return t

    @field_validator("tags")
    def _tags_unique_and_limit_update(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is None:
            return v
        if len(v) > 10:
            raise ValueError("no more than 10 tags are allowed")
        if len(set(v)) != len(v):
            raise ValueError("duplicate tags are not allowed")
        return v


class Challenge(ChallengeCreate):
    id: int
    visible: bool = True
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        orm_mode = True