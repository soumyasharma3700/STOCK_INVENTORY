-- ============================================================================
-- 02_load_data.sql
-- Oracle SQL*Loader / External Directory load reference for processed CSVs.
-- Run after 01_ddl_tables.sql. Update DATA_DIR to your Oracle server path.
-- ============================================================================

-- 1. Create an Oracle directory object pointing to data/processed/
--    (Requires CREATE ANY DIRECTORY privilege)
CREATE OR REPLACE DIRECTORY inv_data_dir AS '/opt/oracle/data/inventory_stockout/processed';

-- 2. Example External Table pattern for DIM_WAREHOUSE (repeat or use SQL*Loader)
--    Below are SQL*Plus / SQLcl compatible LOAD commands (Oracle SQLcl):
/*
SET SQLFORMAT csv
LOAD dim_date          ../data/processed/dim_date.csv
LOAD dim_warehouse     ../data/processed/dim_warehouse.csv
LOAD dim_supplier      ../data/processed/dim_supplier.csv
LOAD dim_product       ../data/processed/dim_product.csv
LOAD fact_sales_daily  ../data/processed/fact_sales_daily.csv
LOAD fact_po_receipts  ../data/processed/fact_po_receipts.csv
LOAD fact_inventory_rop ../data/processed/fact_inventory_rop.csv
COMMIT;
*/

-- 3. Post-load validation checks
SELECT 'DIM_DATE'           AS table_name, COUNT(*) AS row_count FROM dim_date
UNION ALL
SELECT 'DIM_WAREHOUSE',      COUNT(*) FROM dim_warehouse
UNION ALL
SELECT 'DIM_SUPPLIER',       COUNT(*) FROM dim_supplier
UNION ALL
SELECT 'DIM_PRODUCT',        COUNT(*) FROM dim_product
UNION ALL
SELECT 'FACT_SALES_DAILY',   COUNT(*) FROM fact_sales_daily
UNION ALL
SELECT 'FACT_PO_RECEIPTS',   COUNT(*) FROM fact_po_receipts
UNION ALL
SELECT 'FACT_INVENTORY_ROP', COUNT(*) FROM fact_inventory_rop;

-- Verify referential integrity & edge cases loaded
SELECT COUNT(*) AS negative_stock_rows
FROM fact_inventory_rop
WHERE neg_stock_flag = 1;

SELECT COUNT(*) AS zero_sales_pairs
FROM fact_inventory_rop
WHERE zero_sales_flag = 1;
