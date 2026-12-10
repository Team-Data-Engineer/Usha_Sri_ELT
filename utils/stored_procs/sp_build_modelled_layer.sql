-- ======================================================================
-- sp_build_modelled_layer.sql
-- MODELLED: dim_mktsegment, dim_customer, fact_customer_mktsegment.
-- ======================================================================

CREATE OR REPLACE PROCEDURE ${CATALOG}.cust_elt_modelled.sp_build_modelled_layer(p_run_id STRING)
SQL SECURITY INVOKER
BEGIN
  DECLARE v_count   BIGINT;
  DECLARE v_err_msg STRING;

  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    GET DIAGNOSTICS CONDITION 1 v_err_msg = MESSAGE_TEXT;
    CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'MODELLED', 'FAILED', 0, v_err_msg);
    RESIGNAL;
  END;

  CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'MODELLED', 'STARTED', 0, 'Building dims and fact');

  -- Dimension: market segment
  INSERT OVERWRITE ${CATALOG}.cust_elt_modelled.dim_mktsegment
  SELECT
    md5(lower(mktsegment)) AS mktsegment_key,
    mktsegment
  FROM (
    SELECT DISTINCT mktsegment FROM ${CATALOG}.cust_elt_silver.customers
  );

  -- Dimension: customer
  INSERT OVERWRITE ${CATALOG}.cust_elt_modelled.dim_customer
  SELECT
    md5(cast(s.cust_key as STRING)) AS customer_key,
    s.cust_key,
    s.cust_name,
    s.cust_address,
    s.nation_key,
    s.phone,
    s.acctbal,
    md5(lower(s.mktsegment)) AS mktsegment_key
  FROM ${CATALOG}.cust_elt_silver.customers s;

  -- Fact: customers and balance per market segment
  INSERT OVERWRITE ${CATALOG}.cust_elt_modelled.fact_customer_mktsegment
  SELECT
    mktsegment_key,
    count(*)     AS customer_count,
    sum(acctbal) AS total_acctbal,
    avg(acctbal) AS avg_acctbal
  FROM ${CATALOG}.cust_elt_modelled.dim_customer
  GROUP BY mktsegment_key;

  SET v_count = (SELECT count(*) FROM ${CATALOG}.cust_elt_modelled.dim_customer);

  CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'MODELLED', 'SUCCESS', v_count, 'Dims and fact loaded');
END
