-- ======================================================================
-- 00_schemas.sql
-- The 3 layer schemas. The log table uses the existing default schema.
-- ======================================================================

CREATE SCHEMA IF NOT EXISTS ${CATALOG}.cust_elt_bronze;

CREATE SCHEMA IF NOT EXISTS ${CATALOG}.cust_elt_silver;

CREATE SCHEMA IF NOT EXISTS ${CATALOG}.cust_elt_modelled;
