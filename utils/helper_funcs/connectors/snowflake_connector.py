"""Snowflake: Spark connector for tables, Python connector for SQL (views)."""
import os

from utils.helper_funcs.connectors.spark_connector import read_sql_file, split_statements
from utils.helper_funcs.logger.pipeline_logger import log

# Snowflake table name -> Databricks table (inside the catalog)
EXPORT_TABLES = {
    "DIM_MKTSEGMENT":           "cust_elt_modelled.dim_mktsegment",
    "DIM_CUSTOMER":             "cust_elt_modelled.dim_customer",
    "FACT_CUSTOMER_MKTSEGMENT": "cust_elt_modelled.fact_customer_mktsegment_export",
}


def get_spark_write_options(sf):
    """Options for df.write.format("snowflake") (same keys as your notebook)."""
    options = {
        "host":        f"{sf['account']}.snowflakecomputing.com",
        "sfuser":      sf["user"],
        "sfpassword":  sf["password"],
        "sfwarehouse": sf["warehouse"],
        "sfdatabase":  sf["database"],
        "sfschema":    sf["schema"],
    }
    if sf["role"]:
        options["sfrole"] = sf["role"]
    return options


def get_snowflake_connection(sf):
    import snowflake.connector

    connect_args = {
        "account":   sf["account"],
        "user":      sf["user"],
        "password":  sf["password"],
        "warehouse": sf["warehouse"],
    }
    if sf["role"]:
        connect_args["role"] = sf["role"]
    return snowflake.connector.connect(**connect_args)


def export_to_snowflake(spark, settings, run_id, project_root):
    """1. Makes sure the Snowflake database/schema exist
       2. Writes the modelled tables with the Spark Snowflake connector
       3. Creates the Snowflake views from utils/ddl/views/snowflake
    Returns the total number of rows written.
    """
    catalog = settings["catalog"]
    sf = settings["snowflake"]

    conn = get_snowflake_connection(sf)
    cur = conn.cursor()

    try:
        # 1. Database + schema
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {sf['database']}")
        cur.execute(f"CREATE SCHEMA IF NOT EXISTS {sf['database']}.{sf['schema']}")
        cur.execute(f"USE SCHEMA {sf['database']}.{sf['schema']}")

        # 2. Tables
        write_options = get_spark_write_options(sf)
        total_rows = 0
        for sf_table, source_table in EXPORT_TABLES.items():
            df = spark.table(f"{catalog}.{source_table}")
            rows = df.count()
            (df.write
                .format("snowflake")
                .options(**write_options)
                .option("dbtable", sf_table)
                .mode("overwrite")
                .save())
            log(spark, catalog, run_id, "SNOWFLAKE_" + sf_table, "SUCCESS", rows, "Written to Snowflake")
            total_rows += rows

        # 3. Snowflake views (every file in utils/ddl/views/snowflake, in name order)
        views_dir = os.path.join(project_root, "utils", "ddl", "views", "snowflake")
        for file_name in sorted(os.listdir(views_dir)):
            if file_name.endswith(".sql"):
                for statement in split_statements(read_sql_file(os.path.join(views_dir, file_name), {})):
                    cur.execute(statement)

        return total_rows

    finally:
        cur.close()
        conn.close()
