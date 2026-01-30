from __future__ import annotations

from datetime import UTC, datetime

from app.core.journey_search import find_journeys
from app.core.models import FlightEvent


def dt(s: str) -> datetime:
    # s: "YYYY-MM-DD HH:MM"
    return datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)


def test_direct_journey_same_day() -> None:
    events = [
        FlightEvent("XX1234", "BUE", "MAD", dt("2024-09-12 12:00"), dt("2024-09-13 00:00")),
        FlightEvent("XX9999", "BUE", "ROM", dt("2024-09-12 10:00"), dt("2024-09-12 18:00")),
    ]

    journeys = find_journeys(events=events, departure_date=dt("2024-09-12 00:00").date(), origin="BUE", destination="MAD")
    assert len(journeys) == 1
    assert journeys[0].connections == 1
    assert journeys[0].path[0].flight_number == "XX1234"


def test_two_leg_journey_within_connection_limit() -> None:
    events = [
        FlightEvent("XX1234", "BUE", "MAD", dt("2024-09-12 12:00"), dt("2024-09-13 00:00")),
        # departs 2 hours after arrival, ok
        FlightEvent("XX2345", "MAD", "PMI", dt("2024-09-13 02:00"), dt("2024-09-13 03:00")),
    ]

    journeys = find_journeys(events=events, departure_date=dt("2024-09-12 00:00").date(), origin="BUE", destination="PMI")
    assert len(journeys) == 1
    assert journeys[0].connections == 2
    assert [e.flight_number for e in journeys[0].path] == ["XX1234", "XX2345"]


def test_two_leg_rejected_if_connection_wait_too_long() -> None:
    events = [
        FlightEvent("XX1234", "BUE", "MAD", dt("2024-09-12 12:00"), dt("2024-09-13 00:00")),
        # 5h wait, too long
        FlightEvent("XX2345", "MAD", "PMI", dt("2024-09-13 05:00"), dt("2024-09-13 06:00")),
    ]
    journeys = find_journeys(events=events, departure_date=dt("2024-09-12 00:00").date(), origin="BUE", destination="PMI")
    assert journeys == []


def test_two_leg_rejected_if_total_duration_exceeds_24h() -> None:
    events = [
        FlightEvent("XX1234", "BUE", "MAD", dt("2024-09-12 12:00"), dt("2024-09-13 00:00")),
        # arrives after 24h total from first departure
        FlightEvent("XX2345", "MAD", "PMI", dt("2024-09-13 02:00"), dt("2024-09-13 13:01")),
    ]
    journeys = find_journeys(events=events, departure_date=dt("2024-09-12 00:00").date(), origin="BUE", destination="PMI")
    assert journeys == []

