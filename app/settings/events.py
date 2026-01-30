# pyright: reportMissingImports=false
from __future__ import annotations

from pydantic_settings import BaseSettings  # pyright: ignore[reportMissingImports]


class EventsSettings(BaseSettings):
    class Config:
        env_file = "app/env/events.env"

    EVENTS_API_BASE_URL: str = "http://localhost:8001"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    @classmethod
    def load(cls) -> "EventsSettings":
        return cls()

