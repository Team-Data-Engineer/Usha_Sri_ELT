# Customer ELT Project (S3 → Databricks → Snowflake)

S3 `customer.csv` → **Bronze** → **Silver** → **Modelled** (dims + fact) → **Snowflake**.
Every step writes to `<catalog>.default.cust_elt_pipeline_log` (no `print`).

## Folder structure

```
cust_elt_project/
├── README.md
├── requirements.txt                     snowflake-connector-python (for the Snowflake MV)
├── .gitignore                           keeps config/.env out of Git
├── config/
│   └── .env.example                     copy to config/.env and fill in
├── jobs/                                ★ one script per job
│   ├── setup_job.py                     creates tables, stored procs, views
│   ├── extract_job.py                   S3 customer.csv → bronze
│   ├── transform_job.py                 bronze → silver → modelled → export table
│   ├── export_snowflake_job.py          modelled → Snowflake + Snowflake MV
│   ├── run_full_pipeline.py             runs extract → transform → export
│   └── set_env_job.py                   OPTIONAL: .env → env vars / ~/.bashrc
└── utils/
    ├── ddl/
    │   ├── tables/
    │   │   ├── 00_schemas.sql                               cust_elt_bronze / silver / modelled
    │   │   ├── 01_pipeline_log.sql
    │   │   ├── 02_silver_customers.sql
    │   │   ├── 03_modelled_dim_mktsegment.sql
    │   │   ├── 04_modelled_dim_customer.sql
    │   │   ├── 05_modelled_fact_customer_mktsegment.sql
    │   │   └── 06_modelled_fact_customer_mktsegment_export.sql
    │   └── views/
    │       ├── databricks/v_latest_run_log.sql
    │       └── snowflake/mv_customers_by_mktsegment.sql   (runs in Snowflake)
    ├── dml/
    │   └── 01_transform.sql             the CALLs for the transform job, in order
    ├── stored_procs/
    │   ├── sp_cust_elt_log.sql
    │   ├── sp_transform_bronze_to_silver.sql
    │   ├── sp_build_modelled_layer.sql
    │   └── sp_build_export_layer.sql
    └── helper_funcs/
        ├── connectors/
        │   ├── spark_connector.py       get_spark, get_dbutils, run_sql_file
        │   ├── s3_connector.py          read_csv_from_s3 (access keys or external location)
        │   └── snowflake_connector.py   Spark connector for tables, Python connector for the MV
        ├── date_handler/
        │   └── date_utils.py            now_utc, today_str, make_run_id, get_run_id
        ├── getter_setter/
        │   ├── env_manager.py           EnvManager getter/setter
        │   └── settings.py              loads all settings + secrets in one place
        └── logger/
            └── pipeline_logger.py       log()
```

Bronze has no DDL file and no stored procedure: `extract_job.py` writes it with Spark, because the S3 read needs the AWS access keys.

## One-time setup

1. Upload the project to Databricks (Git folder, CLI `import-dir`, or Import).
2. Copy `config/.env.example` to `config/.env` and fill it in.
3. Secret scopes. The Snowflake one already exists from your notebook (`snowflake`: `username`, `password`). Add one for AWS:
   ```
   databricks secrets create-scope aws
   databricks secrets put-secret aws access_key
   databricks secrets put-secret aws secret_key
   ```
4. Run `jobs/setup_job.py`.

## Running

**From a notebook** in the project root:
```python
%pip install -q snowflake-connector-python
dbutils.library.restartPython()
```
```python
import os, runpy
PROJECT_ROOT = os.getcwd()
runpy.run_path(f"{PROJECT_ROOT}/jobs/run_full_pipeline.py", run_name="__main__")
display(spark.sql("SELECT * FROM workspace.default.v_cust_elt_latest_run_log ORDER BY log_time"))
```

**As a Databricks Job (production): 3 Python script tasks**

| Task | Script | Depends on |
|---|---|---|
| extract | `jobs/extract_job.py` | – |
| transform | `jobs/transform_job.py` | extract |
| export_snowflake | `jobs/export_snowflake_job.py` | transform |

Give every task the parameters `["--run_id", "{{job.run_id}}"]`, and add `snowflake-connector-python` as a dependency of the export task.

## Changing something

| Change | Then |
|---|---|
| A table, view or stored procedure | Re-run `jobs/setup_job.py` |
| The step order in the transform job | Edit `utils/dml/01_transform.sql` |
| A setting (path, catalog, Snowflake) | Edit `config/.env` |

## Settings and secrets

`settings.py` reads: **1. environment variable → 2. `config/.env` → 3. default**.
AWS keys and Snowflake user/password come from the **secret scopes** when `AWS_SECRET_SCOPE` / `SNOWFLAKE_SECRET_SCOPE` are set.
If S3 is reachable through a Unity Catalog external location, leave all AWS settings empty and the keys are not used.
