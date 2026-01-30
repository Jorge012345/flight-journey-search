from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.events_client import EventsApiClient
from app.core.journey_search import find_journeys, journey_to_response_item
from app.settings.settings import SETTINGS

router = APIRouter()


def get_events_client() -> EventsApiClient:
    return EventsApiClient(base_url=SETTINGS.EVENTS.EVENTS_API_BASE_URL)


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/journeys/search")
async def search_journeys(
    date_: Annotated[date, Query(alias="date")],
    from_: Annotated[str, Query(min_length=3, max_length=3, alias="from")],
    to_: Annotated[str, Query(min_length=3, max_length=3, alias="to")],
    events_client: EventsApiClient = Depends(get_events_client),
):
    try:
        events = await events_client.list_flight_events()
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Events API error: {e}") from e

    journeys = find_journeys(
        events=events,
        departure_date=date_,
        origin=from_,
        destination=to_,
    )
    return [journey_to_response_item(j) for j in journeys]

