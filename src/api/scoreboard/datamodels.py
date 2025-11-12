from __future__ import annotations

from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

SOLVES_MAX = 1000

# class Submission(BaseModel)


class SolveRecord(BaseModel):
    challenge_id: int = Field(..., ge=1)
    points: int = Field(..., ge=0)
    solved_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("solved_at")
    def ensure_tz(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=UTC)
        return v


class ScoreboardEntryCreate(BaseModel):
    user_id: int = Field(..., ge=1)
    username: str | None = Field(None, max_length=100)
    initial_score: int = Field(0, ge=0)
    solves: list[SolveRecord] = Field(default_factory=list)

    @field_validator("username")
    def clean_username(cls, v: str | None) -> str | None:
        if v is None:
            return v
        s = v.strip()
        if not s:
            raise ValueError("username must be non-empty if provided")
        return s

    @field_validator("solves")
    def unique_and_limit_solves(cls, v: list[SolveRecord]) -> list[SolveRecord]:
        if len(v) > SOLVES_MAX:
            raise ValueError("too many solves in a single entry")
        seen: set[int] = set()
        for rec in v:
            if rec.challenge_id in seen:
                raise ValueError("duplicate challenge_id in solves")
            seen.add(rec.challenge_id)
        return v


class ScoreboardEntryUpdate(BaseModel):
    username: str | None = Field(None, max_length=100)
    add_solve: SolveRecord | None = None
    remove_solve_challenge_id: int | None = None

    @field_validator("username")
    def clean_username(cls, v: str | None) -> str | None:
        if v is None:
            return v
        s = v.strip()
        if not s:
            raise ValueError("username must be non-empty if provided")
        return s


class ScoreboardEntry(ScoreboardEntryCreate):
    id: int
    score: int = Field(0, ge=0)
    last_solve_at: datetime | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
