import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel


class Settings(BaseModel):
    log_dir: Path = Path(
        os.environ.get(
            "LOG_DIR",
            # Default to repo-level logs directory
            Path(__file__).resolve().parent.parent.parent / "logs",
        )
    ).resolve()
    timestamp_fmt: str = "%Y-%m-%d %H:%M:%S"

    class Config:
        arbitrary_types_allowed = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()

