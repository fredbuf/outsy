"""Shared resources.

- ``motherduck``: DuckDB connection to ``md:<MOTHERDUCK_DATABASE>``. DuckDB reads the
  token from the ``MOTHERDUCK_TOKEN`` env var, so no secret is passed here.
- ``dbt``: dbt CLI pointed at data/dbt, using data/dbt/profiles.yml.

Assets request resources by parameter name, e.g.:

    def my_asset(context, motherduck: DuckDBResource): ...
"""

import dagster as dg
from dagster_dbt import DbtCliResource
from dagster_duckdb import DuckDBResource

from outsy_dagster.defs.project import MOTHERDUCK_DATABASE, outsy_dbt_project


@dg.definitions
def resources() -> dg.Definitions:
    return dg.Definitions(
        resources={
            "motherduck": DuckDBResource(database=f"md:{MOTHERDUCK_DATABASE}"),
            "dbt": DbtCliResource(project_dir=outsy_dbt_project),
        }
    )
