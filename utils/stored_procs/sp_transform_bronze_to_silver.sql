-- ======================================================================
-- sp_transform_bronze_to_silver.sql
-- TRANSFORM: bronze -> silver.
-- Dedupe on C_CUSTKEY (latest ingest wins), drop null keys, trim text,
-- cast numbers, blank market segment -> UNKNOWN, blank comment -> NULL.
-- ======================================================================

CREATE OR REPLACE PROCEDURE ${CATALOG}.cust_elt_silver.sp_transform_bronze_to_silver(p_run_id STRING)
SQL SECURITY INVOKER
BEGIN
  DECLARE v_count           BIGINT;
  DECLARE v_unknown_segment BIGINT;
  DECLARE v_null_acctbal    BIGINT;
  DECLARE v_err_msg         STRING;

  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    GET DIAGNOSTICS CONDITION 1 v_err_msg = MESSAGE_TEXT;
    CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'SILVER', 'FAILED', 0, v_err_msg);
    RESIGNAL;
  END;

  CALL ${CATALOG}.default.sp_cust_elt_log(p_run_id, 'SILVER', 'STARTED', 0, 'Cleaning bronze customers');

  INSERT OVERWRITE ${CATALOG}.cust_elt_silver.customers
  SELECT
    cast(C_CUSTKEY as BIGINT)   AS cust_key,
    trim(C_NAME)                AS cust_name,
    trim(C_ADDRESS)             AS cust_address,
    cast(C_NATIONKEY as BIGINT) AS nation_key,
    trim(C_PHONE)               AS phone,
    cast(C_ACCTBAL as DOUBLE)   AS acctbal,
    CASE
      WHEN trim(coalesce(C_MKTSEGMENT, '')) = '' THEN 'UNKNOWN'
      ELSE upper(trim(C_MKTSEGMENT))
    END                         AS mktsegment,
    nullif(trim(C_COMMENT), '') AS customer_comment
  FROM (
    SELECT C_CUSTKEY, C_NAME, C_ADDRESS, C_NATIONKEY, C_PHONE, C_ACCTBAL, C_MKTSEGMENT, C_COMMENT,
           row_number() OVER (PARTITION BY C_CUSTKEY ORDER BY _ingested_at DESC) AS rn
    FROM ${CATALOG}.cust_elt_bronze.customers
    WHERE C_CUSTKEY IS NOT NULL
  )
  WHERE rn = 1;

  SET v_count           = (SELECT count(*) FROM ${CATALOG}.cust_elt_silver.customers);
  SET v_unknown_segment = (SELECT count(*) FROM ${CATALOG}.cust_elt_silver.customers WHERE mktsegment = 'UNKNOWN');
  SET v_null_acctbal    = (SELECT count(*) FROM ${CATALOG}.cust_elt_silver.customers WHERE acctbal IS NULL);

  CALL ${CATALOG}.default.sp_cust_elt_log(
    p_run_id, 'SILVER', 'SUCCESS', v_count,
    concat('unknown_mktsegment_rows=', cast(v_unknown_segment AS STRING),
           ', null_acctbal_rows=', cast(v_null_acctbal AS STRING))
  );
END
