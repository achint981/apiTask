from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from app.core.config import get_settings
from app.models.logs import LogRecord


class LogParseError(Exception):
    """Raised when a log line cannot be parsed."""


@dataclass
class LogRepository:
    log_dir: Path
    timestamp_fmt: str

    def _parse_timestamp(self, raw: str) -> datetime:
        try:
            return datetime.strptime(raw, self.timestamp_fmt)
        except ValueError:
            raise LogParseError(
                f"Invalid timestamp format. Expected '{self.timestamp_fmt}'. Got '{raw}'."
            )

    def _parse_line(self, line: str, source: str, line_no: int) -> LogRecord:
        parts = line.rstrip("\n").split("\t", 3)
        if len(parts) != 4:
            raise LogParseError(
                f"Malformed log line at {source}:{line_no}. Expected 4 tab-separated fields."
            )

        ts_raw, level, component, message = parts
        timestamp = self._parse_timestamp(ts_raw)
        log_id = f"{source}:{line_no}"
        return LogRecord(
            log_id=log_id,
            timestamp=timestamp,
            level=level,
            component=component,
            message=message,
        )

    def load_all(self) -> List[LogRecord]:
        if not self.log_dir.exists() or not self.log_dir.is_dir():
            raise FileNotFoundError(
                f"Log directory '{self.log_dir}' does not exist or is not a directory."
            )

        entries: List[LogRecord] = []
        for file_path in sorted(self.log_dir.glob("*.log")):
            with file_path.open("r", encoding="utf-8") as fh:
                for idx, raw_line in enumerate(fh, start=1):
                    if not raw_line.strip():
                        continue
                    entry = self._parse_line(raw_line, file_path.name, idx)
                    entries.append(entry)
        return entries


@dataclass
class LogService:
    repo: LogRepository

    def get_logs(
        self,
        level: Optional[str],
        component: Optional[str],
        start_time: Optional[datetime],
        end_time: Optional[datetime],
    ) -> List[LogRecord]:
        records = self.repo.load_all()

        def matches(record: LogRecord) -> bool:
            if level and record.level.lower() != level.lower():
                return False
            if component and record.component.lower() != component.lower():
                return False
            if start_time and record.timestamp < start_time:
                return False
            if end_time and record.timestamp > end_time:
                return False
            return True

        return [record for record in records if matches(record)]

    def get_log_by_id(self, log_id: str) -> Optional[LogRecord]:
        records = self.repo.load_all()
        for record in records:
            if record.log_id == log_id:
                return record
        return None

    def get_stats(self) -> List[LogRecord]:
        return self.repo.load_all()


def get_log_service() -> LogService:
    settings = get_settings()
    repo = LogRepository(log_dir=settings.log_dir, timestamp_fmt=settings.timestamp_fmt)
    return LogService(repo=repo)

