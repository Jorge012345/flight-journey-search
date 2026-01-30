from __future__ import annotations

import asyncio
from datetime import UTC, datetime

import pytest

pytest.importorskip("fastapi")

from app.apis.v1.router import search_journeys
from app.core.events_client import InMemoryEventsSource
from app.core.models import FlightEvent


def dt(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)


def test_search_endpoint_returns_expected_shape() -> None:
    events = [
        FlightEvent("XX1234", "BUE", "MAD", dt("2024-09-12 12:00"), dt("2024-09-13 00:00")),
        FlightEvent("XX2345", "MAD", "PMI", dt("2024-09-13 02:00"), dt("2024-09-13 03:00")),
    ]

    source = InMemoryEventsSource(events)

    data = asyncio.run(
        search_journeys(
            date_=dt("2024-09-12 00:00").date(),
            from_="BUE",
            to_="PMI",
            events_client=source,
        )
    )
    assert isinstance(data, list)
    assert data[0]["connections"] == 2
    assert data[0]["path"][0]["flight_number"] == "XX1234"
    assert data[0]["path"][0]["from"] == "BUE"
    assert data[0]["path"][0]["to"] == "MAD"
    assert data[0]["path"][0]["departure_time"] == "2024-09-12 12:00"
    assert data[0]["path"][0]["arrival_time"] == "2024-09-13 00:00"

