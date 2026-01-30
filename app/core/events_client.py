from __future__ import annotations

from typing import Iterable

import httpx  # pyright: ignore[reportMissingImports]

from .models import FlightEvent


class EventsApiClient:
    """
    Minimal client for the Flight Events API.

    Expected endpoint:
      GET /flight-events -> JSON array of events
    """

    def __init__(self, base_url: str, timeout_s: float = 10.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_s

    async def list_flight_events(self) -> list[FlightEvent]:
        url = f"{self._base_url}/flight-events"
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()

        if not isinstance(data, list):
            raise ValueError("Events API response must be a JSON array")
        return [FlightEvent.from_api(item) for item in data]


class InMemoryEventsSource:
    """Test helper: provides events without HTTP."""

    def __init__(self, events: Iterable[FlightEvent]) -> None:
        self._events = list(events)

    async def list_flight_events(self) -> list[FlightEvent]:
        return list(self._events)

