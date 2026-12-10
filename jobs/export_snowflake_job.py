"""EXPORT JOB: modelled tables -> Snowflake + Snowflake materialized view.
Skipped (logged as SKIPPED) when SNOWFLAKE_ENABLED is not true.
"""
import os
import sys

try:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    PROJECT_ROOT = os.path.dirname(os.getcwd())
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from utils.helper_funcs.connectors.spark_connector import get_spark, get_dbutils
from utils.helper_funcs.date_handler.date_utils import get_run_id
from utils.helper_funcs.getter_setter.settings import load_settings
from utils.helper_funcs.logger.pipeline_logger import log


def run(spark, settings, run_id):
    catalog = settings["catalog"]

    if not settings["snowflake_enabled"]:
        log(spark, catalog, run_id, "JOB_EXPORT_SNOWFLAKE", "SKIPPED", 0, "SNOWFLAKE_ENABLED is not true")
        return

    log(spark, catalog, run_id, "JOB_EXPORT_SNOWFLAKE", "STARTED", 0, "Exporting modelled tables to Snowflake")
    try:
        from utils.helper_funcs.connectors.snowflake_connector import export_to_snowflake
        rows = export_to_snowflake(spark, settings, run_id, PROJECT_ROOT)
        log(spark, catalog, run_id, "JOB_EXPORT_SNOWFLAKE", "SUCCESS", rows, "Tables and views ready in Snowflake")
    except Exception as e:
        log(spark, catalog, run_id, "JOB_EXPORT_SNOWFLAKE", "FAILED", 0, e)
        raise


if __name__ == "__main__":
    spark = get_spark()
    run(spark, load_settings(PROJECT_ROOT, get_dbutils()), get_run_id())
