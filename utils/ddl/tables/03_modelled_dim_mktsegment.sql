-- ======================================================================
-- 03_modelled_dim_mktsegment.sql
-- Modelled dimension: market segments.
-- ======================================================================

CREATE TABLE IF NOT EXISTS ${CATALOG}.cust_elt_modelled.dim_mktsegment (
  mktsegment_key STRING,
  mktsegment     STRING
);
