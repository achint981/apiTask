from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List

from pydantic import BaseModel
from collections import Counter


@dataclass
class LogRecord:
    log_id: str
    timestamp: datetime
    level: str
    component: str
    message: str


class LogEntry(BaseModel):
    log_id: str
    timestamp: datetime
    level: str
    component: str
    message: str

    @classmethod
    def from_record(cls, record: LogRecord) -> "LogEntry":
        return cls(
            log_id=record.log_id,
            timestamp=record.timestamp,
            level=record.level,
            component=record.component,
            message=record.message,
        )


class LogStats(BaseModel):
    total: int
    by_level: Dict[str, int]
    by_component: Dict[str, int]

    @classmethod
    def from_records(cls, records: List[LogRecord]) -> "LogStats":
        level_counts = Counter([record.level for record in records])
        component_counts = Counter([record.component for record in records])
        return cls(
            total=len(records),
            by_level=dict(level_counts),
            by_component=dict(component_counts),
        )

