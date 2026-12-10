"""Writes to <catalog>.default.cust_elt_pipeline_log through sp_cust_elt_log."""


def log(spark, catalog, run_id, step, status, rows=0, message=""):
    """Writes one log row. status = STARTED / SUCCESS / FAILED / SKIPPED"""
    message = str(message).replace("'", "''")[:2000]
    spark.sql(
        f"CALL {catalog}.default.sp_cust_elt_log('{run_id}', '{step}', '{status}', {int(rows)}, '{message}')"
    )
