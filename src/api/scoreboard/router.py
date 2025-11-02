from fastapi import APIRouter, HTTPException, status

from . import service
from .datamodels import (
    ScoreboardEntry,
    ScoreboardEntryCreate,
    ScoreboardEntryUpdate,
)

router = APIRouter(prefix="/api/scoreboards")


@router.get("/", response_model=list[ScoreboardEntry])
def list_scoreboard(top: int | None = None):
    return service.list_entries(top=top)


@router.post("/", response_model=ScoreboardEntry, status_code=status.HTTP_201_CREATED)
def create_entry(payload: ScoreboardEntryCreate):
    return service.create_entry(payload)


@router.get("/{eid}", response_model=ScoreboardEntry)
def get_entry(eid: int):
    e = service.get_entry(eid)
    if not e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return e


@router.put("/{eid}", response_model=ScoreboardEntry)
def update_entry(eid: int, payload: ScoreboardEntryUpdate):
    try:
        updated = service.update_entry(eid, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return updated


@router.delete("/{eid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_entry(eid: int):
    ok = service.delete_entry(eid)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
