-- ======================================================================
-- sp_build_export_layer.sql
-- EXPORT TABLE: fact + market segment name, sent to Snowflake.
-- ======================================================================

CREATE OR REPLACE PROCEDURE ${CATALOG}.cust_elt_modelled.sp_build_export_layer(p_run_id STRING)
SQL SECURITY INVOKER
BEGIN
  DECLARE v_count   BIGINT;
  DECLARE v_err_msg STRING;

  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    GET DIAGNOSTICS CONDITION 1 v_err_msg = MESSAGE_TEXT;
    CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'EXPORT_TABLE', 'FAILED', 0, v_err_msg);
    RESIGNAL;
  END;

  CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'EXPORT_TABLE', 'STARTED', 0, 'Building fact export table');

  INSERT OVERWRITE ${CATALOG}.cust_elt_modelled.fact_customer_mktsegment_export
  SELECT
    f.mktsegment_key,
    m.mktsegment,
    f.customer_count,
    f.total_acctbal,
    f.avg_acctbal
  FROM ${CATALOG}.cust_elt_modelled.fact_customer_mktsegment f
  JOIN ${CATALOG}.cust_elt_modelled.dim_mktsegment m
    ON f.mktsegment_key = m.mktsegment_key;

  SET v_count = (SELECT count(*) FROM ${CATALOG}.cust_elt_modelled.fact_customer_mktsegment_export);

  CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'EXPORT_TABLE', 'SUCCESS', v_count, 'Fact export table loaded');
END
