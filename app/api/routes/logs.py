from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.models.logs import LogEntry, LogStats
from app.services.logs import LogParseError, LogService, get_log_service

router = APIRouter()


@router.get("", response_model=List[LogEntry])
def list_logs(
    level: Optional[str] = Query(None, description="Filter by log level"),
    component: Optional[str] = Query(None, description="Filter by component"),
    start_time: Optional[datetime] = Query(
        None, description="Filter logs after this timestamp (ISO 8601)"
    ),
    end_time: Optional[datetime] = Query(
        None, description="Filter logs before this timestamp (ISO 8601)"
    ),
    service: LogService = Depends(get_log_service),
):
    try:
        records = service.get_logs(level, component, start_time, end_time)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except LogParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return [LogEntry.from_record(record) for record in records]


@router.get("/stats", response_model=LogStats)
def log_stats(service: LogService = Depends(get_log_service)):
    try:
        records = service.get_stats()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except LogParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return LogStats.from_records(records)


@router.get("/{log_id}", response_model=LogEntry)
def get_log_by_id(log_id: str, service: LogService = Depends(get_log_service)):
    try:
        record = service.get_log_by_id(log_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    except LogParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if not record:
        raise HTTPException(status_code=404, detail="Log entry not found")

    return LogEntry.from_record(record)

