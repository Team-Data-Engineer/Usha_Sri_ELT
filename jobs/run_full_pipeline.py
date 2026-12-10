"""FULL PIPELINE: runs every job in order with ONE run id.
Use this for a manual run or a one-task job.

  extract -> transform -> export to Snowflake
"""
import os
import sys

try:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    PROJECT_ROOT = os.path.dirname(os.getcwd())
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from jobs import extract_job, transform_job, export_snowflake_job
from utils.helper_funcs.connectors.spark_connector import get_spark, get_dbutils
from utils.helper_funcs.date_handler.date_utils import get_run_id
from utils.helper_funcs.getter_setter.settings import load_settings
from utils.helper_funcs.logger.pipeline_logger import log

if __name__ == "__main__":
    spark = get_spark()
    settings = load_settings(PROJECT_ROOT, get_dbutils())
    catalog = settings["catalog"]
    run_id = get_run_id()

    log(spark, catalog, run_id, "PIPELINE", "STARTED", 0, "Customer ELT pipeline started")
    try:
        extract_job.run(spark, settings, run_id)
        transform_job.run(spark, settings, run_id)
        export_snowflake_job.run(spark, settings, run_id)
        log(spark, catalog, run_id, "PIPELINE", "SUCCESS", 0, "Customer ELT pipeline finished")
    except Exception as e:
        log(spark, catalog, run_id, "PIPELINE", "FAILED", 0, e)
        raise
