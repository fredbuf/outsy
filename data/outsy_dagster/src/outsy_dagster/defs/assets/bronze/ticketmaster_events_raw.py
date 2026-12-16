"""Bronze: land Ticketmaster payloads into MotherDuck. No API calls here."""

import json
from datetime import datetime, timezone
from typing import Any

import dagster as dg
from dagster_duckdb import DuckDBResource


@dg.asset(
    key_prefix=["bronze"],
    group_name="bronze",
    kinds={"duckdb"},
    ins={
        "ticketmaster_events": dg.AssetIn(key_prefix=["ingest"]),
    },
    description=(
        "Writes ingest/ticketmaster_events into bronze.ticketmaster_events_raw "
        "on MotherDuck (raw JSON + load metadata)."
    ),
)
def ticketmaster_events_raw(
    context: dg.AssetExecutionContext,
    ticketmaster_events: dict[str, Any],
    motherduck: DuckDBResource,
) -> dg.MaterializeResult:
    events = ticketmaster_events["events"]
    window_start = ticketmaster_events["window_start"]
    window_end = ticketmaster_events["window_end"]

    loaded_at = datetime.now(timezone.utc)
    run_id = context.run_id
    rows = [
        (
            ev["id"],
            json.dumps(ev),
            loaded_at,
            run_id,
            window_start,
            window_end,
        )
        for ev in events
    ]

    with motherduck.get_connection() as conn:
        conn.execute("CREATE SCHEMA IF NOT EXISTS bronze")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bronze.ticketmaster_events_raw (
                source_event_id VARCHAR PRIMARY KEY,
                payload JSON,
                loaded_at TIMESTAMPTZ,
                dagster_run_id VARCHAR,
                window_start VARCHAR,
                window_end VARCHAR
            )
            """
        )
        # Full refresh for this asset's scope (near-term raw snapshot).
        conn.execute("DELETE FROM bronze.ticketmaster_events_raw")
        if rows:
            conn.executemany(
                """
                INSERT INTO bronze.ticketmaster_events_raw
                (source_event_id, payload, loaded_at, dagster_run_id, window_start, window_end)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
        count = conn.execute(
            "SELECT count(*) FROM bronze.ticketmaster_events_raw"
        ).fetchone()[0]

    context.log.info(f"Landed {count} events in bronze.ticketmaster_events_raw")
    return dg.MaterializeResult(
        metadata={
            "events_landed": count,
            "pages_requested_cap": ticketmaster_events.get("max_pages"),
            "page_size": ticketmaster_events.get("size"),
            "window_start": window_start,
            "window_end": window_end,
            "table": "bronze.ticketmaster_events_raw",
        }
    )
