-- ======================================================================
-- 04_modelled_dim_customer.sql
-- Modelled dimension: customers.
-- ======================================================================

CREATE TABLE IF NOT EXISTS ${CATALOG}.cust_elt_modelled.dim_customer (
  customer_key   STRING,
  cust_key       BIGINT,
  cust_name      STRING,
  cust_address   STRING,
  nation_key     BIGINT,
  phone          STRING,
  acctbal        DOUBLE,
  mktsegment_key STRING
);
