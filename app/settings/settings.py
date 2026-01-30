"""Global settings (project1-style)."""

from __future__ import annotations

from typing import NamedTuple

from .events import EventsSettings


class Settings(NamedTuple):
    EVENTS: EventsSettings


SETTINGS = Settings(EVENTS=EventsSettings.load())
