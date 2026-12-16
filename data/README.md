# Outsy data platform (POC scaffold)

**Dagster** + **dbt** on **MotherDuck** (database `outsy`). The Next.js product still reads Supabase.

## Layout

```text
data/
  outsy_dagster/                    # Dagster project (orchestration)
    src/outsy_dagster/
      definitions.py                # loads everything under defs/
      components/                   # custom reusable components
      defs/
        assets/{poc,ingest,bronze}/
        jobs/  schedules/  sensors/
        resources/  asset_checks/  partitions/
    config/.env.example
  dbt/                              # dbt project (SQL transforms)
  README.md
```

| Tool | Job |
|------|-----|
| **Dagster** | *When* things run, *what* assets exist, retries, logs, UI |
| **dbt** | *How* raw tables become clean staging → intermediate → marts (SQL) |

Dagster will later *orchestrate* dbt (`dbt build` as assets). They are separate tools that plug together.

## Run Dagster locally

```bash
cd data/outsy_dagster
uv sync
uv run dg list defs    # see registered assets
uv run dg dev          # UI at http://localhost:3000
```

In the UI:

1. **Assets** → `poc/motherduck_ping` → **Materialize** (proves MotherDuck token).
2. Put `TICKETMASTER_API_KEY` in `.env`, restart `dg dev`.
3. **Assets** → materialize **`bronze/ticketmaster_events_raw`** (Dagster will also run upstream **`ingest/ticketmaster_events`**).

Two steps (easier to debug):
- `ingest/ticketmaster_events` — HTTP fetch only (config: pages / date window)
- `bronze/ticketmaster_events_raw` — write to MotherDuck only

Or launch the job **`ticketmaster_bronze_job`** (Jobs in the UI, or CLI below) — runs both in order.

```bash
uv run dg launch --job ticketmaster_bronze_job
```

**Schedule:** `ticketmaster_bronze_daily` — cron `0 10 * * *` UTC (same as Vercel W1).  
In `dg dev` → **Automation** / **Schedules** → turn it **ON**. Schedules only fire while the Dagster daemon is running (`dg dev` includes it locally).


## MotherDuck setup (one time)

```bash
cd data/outsy_dagster
cp config/.env.example .env            # then paste MOTHERDUCK_TOKEN into .env (gitignored)
cp ../dbt/profiles.yml.example ../dbt/profiles.yml
uv sync
uv run --env-file .env python scripts/create_motherduck_db.py   # CREATE DATABASE IF NOT EXISTS outsy
```

- Dagster resource `motherduck` = `DuckDBResource(database="md:<MOTHERDUCK_DATABASE>")`; resource `dbt` = dbt CLI on `data/dbt`.
- Every dbt model is a Dagster asset (`defs/assets/dbt/outsy_dbt.py`).

### dbt environments (`DBT_TARGET`)

| Target | Where models land | Use |
|--------|-------------------|-----|
| **`dev`** (default) | `dbt_clementcervetti_staging`, `_intermediate`, `_marts` | Day-to-day development |
| **`prod`** | `staging`, `intermediate`, `marts` | Production / shared serving |
| **`local`** | same personal prefix, on `data/.duckdb/outsy_local.duckdb` | Offline, no MotherDuck |

Controlled by `macros/generate_schema_name.sql` + `DBT_DEV_SCHEMA` in `.env`.  
**Bronze** from Dagster stays shared (`bronze.*`) — only dbt-built models are isolated per env.

## dbt

```bash
cd data/dbt
set -a; source ../outsy_dagster/.env; set +a
../outsy_dagster/.venv/bin/dbt debug --profiles-dir .
# DBT_TARGET=dev|prod|local
../outsy_dagster/.venv/bin/dbt build --profiles-dir .
```

## Mental model (refresh)

```text
API / scrape ──► Dagster asset (Python) ──► bronze tables
                                              │
                                         dbt models
                                              ▼
                                    staging → intermediate → marts
                                              │
                                    product / analytics reads marts
```

- **Asset** (Dagster): a durable data product you care about (table, file, report).
- **Materialize**: run the code that produces/updates that asset.
- **dbt model**: one SQL `SELECT` that creates a view/table; models `ref()` each other.
- **Layering**: keep raw messy data upstream; only marts look like product schemas.
