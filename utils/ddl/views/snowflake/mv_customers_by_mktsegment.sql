-- ======================================================================
-- mv_customers_by_mktsegment.sql
-- Runs in SNOWFLAKE (not Databricks) after FACT_CUSTOMER_MKTSEGMENT is written.
-- Snowflake MVs: one table only, no joins, Enterprise edition or higher.
-- ======================================================================

CREATE OR REPLACE MATERIALIZED VIEW MV_CUSTOMERS_BY_MKTSEGMENT AS
SELECT
    mktsegment,
    sum(customer_count) AS customers,
    sum(total_acctbal) AS total_acctbal
FROM FACT_CUSTOMER_MKTSEGMENT
GROUP BY mktsegment;
