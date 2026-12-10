"""SETUP JOB: creates every object the pipeline needs.
Run once, and again after changing any file in utils/ddl or utils/stored_procs.

  1. utils/ddl/tables/            schemas + tables
  2. utils/stored_procs/          all stored procedures (sp_cust_elt_log first)
  3. utils/ddl/views/databricks/  log view
"""
import os
import sys

try:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    PROJECT_ROOT = os.path.dirname(os.getcwd())
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from utils.helper_funcs.connectors.spark_connector import get_spark, get_dbutils, run_sql_file
from utils.helper_funcs.date_handler.date_utils import get_run_id
from utils.helper_funcs.getter_setter.settings import load_settings
from utils.helper_funcs.logger.pipeline_logger import log

UTILS_DIR = os.path.join(PROJECT_ROOT, "utils")

# sp_cust_elt_log first: every other procedure calls it
STORED_PROCS = [
    "sp_cust_elt_log.sql",
    "sp_transform_bronze_to_silver.sql",
    "sp_build_modelled_layer.sql",
    "sp_build_export_layer.sql",
]


def sql_files(folder):
    """All .sql files in a folder, in name order."""
    return [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.endswith(".sql")]


def run(spark, settings, run_id):
    catalog = settings["catalog"]
    values = {"CATALOG": catalog}
    count = 0

    try:
        # 1. Tables (log table is created here, so logging starts after this)
        for path in sql_files(os.path.join(UTILS_DIR, "ddl", "tables")):
            count += run_sql_file(spark, path, values)

        # 2. Stored procedures
        for file_name in STORED_PROCS:
            count += run_sql_file(spark, os.path.join(UTILS_DIR, "stored_procs", file_name), values, is_procedure=True)

        # 3. Databricks views
        for path in sql_files(os.path.join(UTILS_DIR, "ddl", "views", "databricks")):
            count += run_sql_file(spark, path, values)

        log(spark, catalog, run_id, "JOB_SETUP", "SUCCESS", count, "Tables, stored procs and views created")

    except Exception as e:
        try:
            log(spark, catalog, run_id, "JOB_SETUP", "FAILED", count, e)
        except Exception:
            pass    # log table or sp_cust_elt_log may not exist yet
        raise


if __name__ == "__main__":
    spark = get_spark()
    run(spark, load_settings(PROJECT_ROOT, get_dbutils()), get_run_id())
