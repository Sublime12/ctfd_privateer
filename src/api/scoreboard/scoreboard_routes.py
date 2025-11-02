from api.scoreboard import scoreboard_service
from api.scoreboard.scoreboard_datamodels import (
    ScoreboardEntry,
    ScoreboardEntryCreate,
    ScoreboardEntryUpdate,
)
from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/scoreboards")


@router.get("/", response_model=list[ScoreboardEntry])
def list_scoreboard(top: int | None = None):
    return scoreboard_service.list_entries(top=top)


@router.post("/", response_model=ScoreboardEntry, status_code=status.HTTP_201_CREATED)
def create_entry(payload: ScoreboardEntryCreate):
    return scoreboard_service.create_entry(payload)


@router.get("/{eid}", response_model=ScoreboardEntry)
def get_entry(eid: int):
    e = scoreboard_service.get_entry(eid)
    if not e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return e


@router.put("/{eid}", response_model=ScoreboardEntry)
def update_entry(eid: int, payload: ScoreboardEntryUpdate):
    try:
        updated = scoreboard_service.update_entry(eid, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{eid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(eid: int):
    ok = scoreboard_service.delete_entry(eid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
