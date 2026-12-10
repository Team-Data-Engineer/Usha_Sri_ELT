-- ======================================================================
-- sp_cust_elt_log.sql
-- Writes one row to the pipeline log. Every other procedure calls this.
-- ======================================================================

CREATE OR REPLACE PROCEDURE ${CATALOG}.default.sp_cust_elt_log(
  p_run_id STRING,
  p_step   STRING,
  p_status STRING,
  p_rows   BIGINT,
  p_msg    STRING
)
SQL SECURITY INVOKER
BEGIN
  INSERT INTO ${CATALOG}.default.cust_elt_pipeline_log
  VALUES (p_run_id, p_step, p_status, p_rows, p_msg, current_timestamp());
END
