from __future__ import annotations

from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from typing import Iterable

from .models import FlightEvent, Journey


MAX_TOTAL_DURATION = timedelta(hours=24)
MAX_CONNECTION_WAIT = timedelta(hours=4)


def _date_utc(dt: datetime) -> date:
    return dt.astimezone(UTC).date()


def find_journeys(
    *,
    events: Iterable[FlightEvent],
    departure_date: date,
    origin: str,
    destination: str,
) -> list[Journey]:
    origin = origin.upper()
    destination = destination.upper()

    events_list = [e for e in events if _date_utc(e.departure_datetime) == departure_date]

    departures_by_city: dict[str, list[FlightEvent]] = defaultdict(list)
    for e in events:
        departures_by_city[e.departure_city.upper()].append(e)
    for city in departures_by_city:
        departures_by_city[city].sort(key=lambda x: x.departure_datetime)

    journeys: list[Journey] = []

    # Direct flights
    for e in events_list:
        if e.departure_city.upper() != origin:
            continue
        if e.arrival_city.upper() != destination:
            continue
        if e.arrival_datetime < e.departure_datetime:
            continue
        if (e.arrival_datetime - e.departure_datetime) <= MAX_TOTAL_DURATION:
            journeys.append(Journey(path=(e,)))

    # 2-leg journeys
    for first in events_list:
        if first.departure_city.upper() != origin:
            continue
        if first.arrival_datetime < first.departure_datetime:
            continue

        earliest_second_dep = first.arrival_datetime
        latest_second_dep = first.arrival_datetime + MAX_CONNECTION_WAIT
        latest_arrival = first.departure_datetime + MAX_TOTAL_DURATION

        for second in departures_by_city.get(first.arrival_city.upper(), []):
            if second.departure_datetime < earliest_second_dep:
                continue
            if second.departure_datetime > latest_second_dep:
                break
            if second.arrival_datetime < second.departure_datetime:
                continue
            if second.arrival_city.upper() != destination:
                continue
            if second.arrival_datetime > latest_arrival:
                continue
            journeys.append(Journey(path=(first, second)))

    journeys.sort(
        key=lambda j: (
            j.connections,
            j.path[0].departure_datetime,
            j.path[-1].arrival_datetime,
            tuple(e.flight_number for e in j.path),
        )
    )
    return journeys


def journey_to_response_item(journey: Journey) -> dict:
    return {
        "connections": journey.connections,
        "path": [
            {
                "flight_number": e.flight_number,
                "from": e.departure_city,
                "to": e.arrival_city,
                "departure_time": e.departure_datetime.astimezone(UTC)
                .replace(tzinfo=None)
                .strftime("%Y-%m-%d %H:%M"),
                "arrival_time": e.arrival_datetime.astimezone(UTC)
                .replace(tzinfo=None)
                .strftime("%Y-%m-%d %H:%M"),
            }
            for e in journey.path
        ],
    }

