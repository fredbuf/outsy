"""Daily schedule for Ticketmaster ingest → bronze (matches Vercel W1 timing)."""

import dagster as dg

from outsy_dagster.defs.jobs.ticketmaster_bronze_job import ticketmaster_bronze_job

# Same cadence as the POC near-term window cron in vercel.json: 10:00 UTC daily.
ticketmaster_bronze_daily = dg.ScheduleDefinition(
    name="ticketmaster_bronze_daily",
    job=ticketmaster_bronze_job,
    cron_schedule="0 10 * * *",
    execution_timezone="UTC",
    description=(
        "Every day at 10:00 UTC: run ticketmaster_bronze_job "
        "(ingest Montreal Discovery events, then land bronze.ticketmaster_events_raw)."
    ),
)
