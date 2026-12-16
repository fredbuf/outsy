"""Shared paths/config for the Outsy data platform."""

import os
from pathlib import Path

from dagster_dbt import DbtProject

# data/outsy_dagster/src/outsy_dagster/defs/project.py -> data/
DATA_DIR = Path(__file__).resolve().parents[4]
DBT_PROJECT_DIR = DATA_DIR / "dbt"

MOTHERDUCK_DATABASE = os.getenv("MOTHERDUCK_DATABASE", "outsy")

outsy_dbt_project = DbtProject(
    project_dir=DBT_PROJECT_DIR,
    profiles_dir=DBT_PROJECT_DIR,
    target=os.getenv("DBT_TARGET", "dev"),
)
# In `dg dev`, re-parse the dbt project so the manifest is always fresh.
outsy_dbt_project.prepare_if_dev()
