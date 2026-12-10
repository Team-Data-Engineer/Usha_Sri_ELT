"""EXTRACT JOB: S3 customer.csv -> bronze (raw, as-is + ingestion metadata).
Uses Spark because the S3 read needs access keys from the secret scope.
"""
import os
import sys

try:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    PROJECT_ROOT = os.path.dirname(os.getcwd())
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from pyspark.sql import functions as F

from utils.helper_funcs.connectors.s3_connector import read_csv_from_s3
from utils.helper_funcs.connectors.spark_connector import get_spark, get_dbutils
from utils.helper_funcs.date_handler.date_utils import get_run_id
from utils.helper_funcs.getter_setter.settings import load_settings
from utils.helper_funcs.logger.pipeline_logger import log


def run(spark, settings, run_id):
    catalog = settings["catalog"]
    source_path = settings["source_path"]
    bronze_table = f"{catalog}.cust_elt_bronze.customers"

    log(spark, catalog, run_id, "JOB_EXTRACT", "STARTED", 0, "Reading " + source_path)
    try:
        bronze_df = (
            read_csv_from_s3(spark, source_path, settings["aws"])
            .withColumn("_ingested_at", F.current_timestamp())
            .withColumn("_source_file", F.lit(source_path.split("/")[-1]))
            .withColumn("_run_id", F.lit(run_id))
        )

        (bronze_df.write
            .mode("overwrite")
            .option("overwriteSchema", "true")
            .saveAsTable(bronze_table))

        rows = spark.table(bronze_table).count()
        log(spark, catalog, run_id, "JOB_EXTRACT", "SUCCESS", rows, "Bronze table loaded")

    except Exception as e:
        log(spark, catalog, run_id, "JOB_EXTRACT", "FAILED", 0, e)
        raise


if __name__ == "__main__":
    spark = get_spark()
    run(spark, load_settings(PROJECT_ROOT, get_dbutils()), get_run_id())
