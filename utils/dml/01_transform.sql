-- ======================================================================
-- 01_transform.sql
-- DML for jobs/transform_job.py: bronze -> silver -> modelled -> export table.
-- ${CATALOG} and ${RUN_ID} are filled in by the job script.
-- (Extract has no DML file: jobs/extract_job.py writes bronze with Spark.)
-- ======================================================================

-- 1. Bronze -> silver
CALL ${CATALOG}.cust_elt_silver.sp_transform_bronze_to_silver('${RUN_ID}');

-- 2. Silver -> modelled: dimensions + fact
CALL ${CATALOG}.cust_elt_modelled.sp_build_modelled_layer('${RUN_ID}');

-- 3. Modelled: fact export table for Snowflake
CALL ${CATALOG}.cust_elt_modelled.sp_build_export_layer('${RUN_ID}');
