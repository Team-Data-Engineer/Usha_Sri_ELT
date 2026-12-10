-- ======================================================================
-- v_latest_run_log.sql
-- Log rows of the latest pipeline run.
-- Check it with: SELECT * FROM <catalog>.default.v_cust_elt_latest_run_log
-- ======================================================================

CREATE OR REPLACE VIEW ${CATALOG}.default.v_cust_elt_latest_run_log AS
SELECT run_id, step_name, status, rows_processed, message, log_time
FROM ${CATALOG}.default.cust_elt_pipeline_log
WHERE run_id = (
  SELECT run_id
  FROM ${CATALOG}.default.cust_elt_pipeline_log
  WHERE step_name LIKE 'JOB_%'
  ORDER BY log_time DESC
  LIMIT 1
);
