-- ======================================================================
-- 01_pipeline_log.sql
-- Log table: one row per step. status = STARTED / SUCCESS / FAILED / SKIPPED
-- Named cust_elt_pipeline_log so it never clashes with other pipelines.
-- ======================================================================

CREATE TABLE IF NOT EXISTS ${CATALOG}.default.cust_elt_pipeline_log (
  run_id         STRING,
  step_name      STRING,
  status         STRING,
  rows_processed BIGINT,
  message        STRING,
  log_time       TIMESTAMP
);
