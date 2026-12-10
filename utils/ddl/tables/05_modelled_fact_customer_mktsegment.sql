-- ======================================================================
-- 05_modelled_fact_customer_mktsegment.sql
-- Modelled fact: customers and account balance per market segment.
-- ======================================================================

CREATE TABLE IF NOT EXISTS ${CATALOG}.cust_elt_modelled.fact_customer_mktsegment (
  mktsegment_key STRING,
  customer_count BIGINT,
  total_acctbal  DOUBLE,
  avg_acctbal    DOUBLE
);
