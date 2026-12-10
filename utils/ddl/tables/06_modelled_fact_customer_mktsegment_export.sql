-- ======================================================================
-- 06_modelled_fact_customer_mktsegment_export.sql
-- Fact + segment name, sent to Snowflake as FACT_CUSTOMER_MKTSEGMENT.
-- ======================================================================

CREATE TABLE IF NOT EXISTS ${CATALOG}.cust_elt_modelled.fact_customer_mktsegment_export (
  mktsegment_key STRING,
  mktsegment     STRING,
  customer_count BIGINT,
  total_acctbal  DOUBLE,
  avg_acctbal    DOUBLE
);
