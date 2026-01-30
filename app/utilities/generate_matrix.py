from __future__ import annotations

import argparse
import asyncio
import json
from datetime import date, datetime, timedelta
from pathlib import Path

from app.core.events_client import EventsApiClient
from app.core.journey_search import find_journeys
from app.settings.settings import SETTINGS


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


async def _run(start: date, end: date) -> list[dict]:
    client = EventsApiClient(base_url=SETTINGS.EVENTS.EVENTS_API_BASE_URL)
    events = await client.list_flight_events()

    cities = sorted({e.departure_city.upper() for e in events} | {e.arrival_city.upper() for e in events})

    rows: list[dict] = []
    d = start
    while d <= end:
        for origin in cities:
            for dest in cities:
                if origin == dest:
                    continue
                journeys = find_journeys(events=events, departure_date=d, origin=origin, destination=dest)
                rows.append(
                    {
                        "date": d.isoformat(),
                        "from": origin,
                        "to": dest,
                        "connections": 0 if not journeys else min(j.connections for j in journeys),
                        "has_journey": bool(journeys),
                    }
                )
        d += timedelta(days=1)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate connection matrix by date range.")
    parser.add_argument("--start", required=True, help="YYYY-MM-DD (inclusive)")
    parser.add_argument("--end", required=True, help="YYYY-MM-DD (inclusive)")
    parser.add_argument("--output", required=True, help="Output JSON file path")
    args = parser.parse_args()

    start = _parse_date(args.start)
    end = _parse_date(args.end)
    out_path = Path(args.output)

    payload = asyncio.run(_run(start, end))
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

