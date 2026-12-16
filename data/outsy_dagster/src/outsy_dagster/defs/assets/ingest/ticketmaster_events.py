"""Ingest: pull Ticketmaster Discovery pages (Montreal). No warehouse writes."""

import os
from datetime import datetime, timedelta, timezone
from typing import Any

import dagster as dg
import httpx

TM_EVENTS_URL = "https://app.ticketmaster.com/discovery/v2/events.json"
MONTREAL_LATLONG = "45.5019,-73.5674"
RADIUS_KM = "35"
CLASSIFICATIONS = "music,arts,sports"


class TicketmasterIngestConfig(dg.Config):
    """Launch-time knobs (editable in the Dagster UI when you materialize)."""

    max_pages: int = 3
    size: int = 100
    # Rolling window relative to "now" — same idea as Vercel W1 (0–30d).
    start_offset_days: int = 0
    end_offset_days: int = 30


def _iso_z(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fetch_pages(
    api_key: str,
    *,
    start: str,
    end: str,
    max_pages: int,
    size: int,
    log: dg.DagsterLogManager,
) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    with httpx.Client(timeout=60.0) as client:
        for page in range(max_pages):
            params = {
                "apikey": api_key,
                "locale": "*",
                "radius": RADIUS_KM,
                "unit": "km",
                "latlong": MONTREAL_LATLONG,
                "size": str(size),
                "page": str(page),
                "sort": "date,asc",
                "classificationName": CLASSIFICATIONS,
                "startDateTime": start,
                "endDateTime": end,
            }
            log.info(f"Ticketmaster fetch page={page} size={size} window={start}→{end}")
            res = client.get(TM_EVENTS_URL, params=params)
            res.raise_for_status()
            payload = res.json()
            batch = payload.get("_embedded", {}).get("events") or []
            events.extend(batch)
            total_pages = (payload.get("page") or {}).get("totalPages") or 0
            log.info(
                f"page={page}: got {len(batch)} events "
                f"(totalPages reported={total_pages})"
            )
            if page + 1 >= total_pages or not batch:
                break
    return events


@dg.asset(
    key_prefix=["ingest"],
    group_name="ingest",
    kinds={"api"},
    description=(
        "Fetches raw Ticketmaster Discovery JSON for Montreal (near-term window). "
        "Does not write to MotherDuck — see bronze/ticketmaster_events_raw."
    ),
)
def ticketmaster_events(
    context: dg.AssetExecutionContext,
    config: TicketmasterIngestConfig,
) -> dict[str, Any]:
    """Returns a small dict passed to bronze via Dagster's IO manager (in-run)."""
    api_key = os.getenv("TICKETMASTER_API_KEY")
    if not api_key:
        raise dg.Failure(
            description=(
                "Missing TICKETMASTER_API_KEY. Add it to data/outsy_dagster/.env "
                "and restart `dg dev`."
            )
        )

    now = datetime.now(timezone.utc)
    start = _iso_z(now + timedelta(days=config.start_offset_days))
    end = _iso_z(now + timedelta(days=config.end_offset_days))

    events = _fetch_pages(
        api_key,
        start=start,
        end=end,
        max_pages=config.max_pages,
        size=config.size,
        log=context.log,
    )
    with_ids = [ev for ev in events if ev.get("id")]

    context.log.info(f"Fetched {len(with_ids)} Ticketmaster events (API only)")
    return {
        "events": with_ids,
        "window_start": start,
        "window_end": end,
        "max_pages": config.max_pages,
        "size": config.size,
    }
