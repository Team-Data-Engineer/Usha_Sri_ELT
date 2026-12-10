-- ======================================================================
-- 02_silver_customers.sql
-- Silver: cleaned customers (bronze is written by jobs/extract_job.py).
-- ======================================================================

CREATE TABLE IF NOT EXISTS ${CATALOG}.cust_elt_silver.customers (
  cust_key         BIGINT,
  cust_name        STRING,
  cust_address     STRING,
  nation_key       BIGINT,
  phone            STRING,
  acctbal          DOUBLE,
  mktsegment       STRING,
  customer_comment STRING
);
