"""Job: Ticketmaster ingest → bronze land (one launchable unit)."""

import dagster as dg

# Select the bronze table and everything it needs upstream (the ingest asset).
_ticketmaster_selection = dg.AssetSelection.keys(
    ["bronze", "ticketmaster_events_raw"]
).upstream(include_self=True)

ticketmaster_bronze_job = dg.define_asset_job(
    name="ticketmaster_bronze_job",
    description=(
        "Runs ingest/ticketmaster_events then bronze/ticketmaster_events_raw: "
        "fetch Montreal Discovery events and write bronze.ticketmaster_events_raw."
    ),
    selection=_ticketmaster_selection,
    tags={"source": "ticketmaster", "layer": "bronze"},
)
