# `defs/` — what goes where

Dagster auto-loads every Python module under this folder (`load_from_defs_folder` in `definitions.py`). Drop a file here → it appears in the UI (if it defines assets/jobs/…).

| Folder | Purpose | Typical Outsy use |
|--------|---------|-------------------|
| `assets/` | Data products you materialize | Ticketmaster fetch, bronze tables |
| `assets/poc/` | Smoke tests | `hello_outsy` |
| `assets/ingest/` | API/scrape pull logic | TM / Eventbrite adapters |
| `assets/bronze/` | Raw warehouse landings | `bronze.ticketmaster_events_raw` |
| `jobs/` | Bundles of assets to run together | `ticketmaster_daily` |
| `schedules/` | Cron → launch job/assets | Daily 10:00 UTC ingest |
| `sensors/` | Event-driven triggers | Failure Slack, “new data” poll |
| `resources/` | Shared clients (DB, HTTP) | MotherDuck, Ticketmaster API |
| `asset_checks/` | Quality gates on assets | Row count, not-null |
| `partitions/` | Time/key slices of assets | Date windows for TM |

Custom reusable integrations: `../components/` (scaffold with `dg scaffold component`).
