{#
  dbt best practice: isolate developer builds from production schemas.

  - prod  + models.staging (+schema: staging)  →  staging.*
  - dev   + models.staging (+schema: staging)  →  dbt_<who>_staging.*
  - local (file DuckDB) uses the same non-prod rule as dev

  target.schema comes from profiles.yml (DBT_DEV_SCHEMA for dev/local).
  See: https://docs.getdbt.com/docs/build/custom-schemas
#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- set default_schema = target.schema -%}
    {%- if custom_schema_name is none -%}
        {{ default_schema }}
    {%- elif target.name == 'prod' -%}
        {{ custom_schema_name | trim }}
    {%- else -%}
        {{ default_schema }}_{{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
