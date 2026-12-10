"""TRANSFORM JOB: bronze -> silver -> modelled -> export table.
Runs utils/dml/01_transform.sql.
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

DML_FILE = os.path.join(PROJECT_ROOT, "utils", "dml", "01_transform.sql")


def run(spark, settings, run_id):
    catalog = settings["catalog"]
    log(spark, catalog, run_id, "JOB_TRANSFORM", "STARTED", 0, "Building silver and modelled")
    try:
        steps = run_sql_file(spark, DML_FILE, {"CATALOG": catalog, "RUN_ID": run_id})
        log(spark, catalog, run_id, "JOB_TRANSFORM", "SUCCESS", steps, "Transform finished")
    except Exception as e:
        log(spark, catalog, run_id, "JOB_TRANSFORM", "FAILED", 0, e)
        raise


if __name__ == "__main__":
    spark = get_spark()
    run(spark, load_settings(PROJECT_ROOT, get_dbutils()), get_run_id())
