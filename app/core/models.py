from __future__ import annotations

from datetime import UTC, datetime
from typing import NamedTuple


def parse_utc_datetime(value: str) -> datetime:
    v = value.strip()
    if v.endswith("Z"):
        v = v[:-1] + "+00:00"
    dt = datetime.fromisoformat(v)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


class FlightEvent(NamedTuple):
    flight_number: str
    departure_city: str
    arrival_city: str
    departure_datetime: datetime
    arrival_datetime: datetime

    @staticmethod
    def from_api(payload: dict) -> "FlightEvent":
        return FlightEvent(
            flight_number=str(payload["flight_number"]),
            departure_city=str(payload["departure_city"]),
            arrival_city=str(payload["arrival_city"]),
            departure_datetime=parse_utc_datetime(str(payload["departure_datetime"])),
            arrival_datetime=parse_utc_datetime(str(payload["arrival_datetime"])),
        )


class Journey(NamedTuple):
    path: tuple[FlightEvent, ...]

    @property
    def connections(self) -> int:
        return len(self.path)

