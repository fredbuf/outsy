# Outsy data architecture (ADR)

Status: **accepted** (scaffold in progress)  
Date: 2026-12-16

## Decision

| Concern | Choice |
|---------|--------|
| Warehouse / app DB (end state) | **MotherDuck** (all product tables: catalog + social) |
| Auth | **Supabase Auth only** (JWT); Supabase Postgres retired later |
| Orchestration | **Local OSS Dagster** (`dg dev`) first; no Dagster+ yet |
| Transforms | **dbt** with `dbt-duckdb` on MotherDuck |
| dbt envs | **`dev`** → `dbt_<who>_staging|…`; **`prod`** → `staging|intermediate|marts`; **`local`** → file DuckDB + personal schemas |
| Phase 1 now | Dagster ingest→bronze Ticketmaster; dbt env split ready; models next |

## Why

- Free / cheap at Montreal scale; Absinthe precedent for Dagster + MotherDuck.
- Product will eventually read/write MotherDuck via Next.js server routes; Auth stays on Supabase.
- Social serving writes go **directly** to MotherDuck (not waiting on Dagster). Optional later: sync `auth.users` into bronze for analytics.

## Rejected for primary store

Amazon Redshift, Databricks (commercial cost / ToS), BigQuery-as-serving, Supabase-only medallion (conflicts with full MotherDuck serving).

## Current repo

- `data/outsy_dagster` — Dagster project
- `data/dbt` — dbt project (empty models: staging / intermediate / marts)
