"""Every dbt model in data/dbt becomes a Dagster asset."""

import dagster as dg
from dagster_dbt import DbtCliResource, dbt_assets

from outsy_dagster.defs.project import outsy_dbt_project


@dbt_assets(manifest=outsy_dbt_project.manifest_path)
def outsy_dbt_models(context: dg.AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()
