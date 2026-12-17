-- ============================================================================
-- 04_views_and_queries.sql
-- Oracle SQL Analytical Views & Operational Queries
-- ============================================================================

-- 1. Warehouse & Category Inventory Health View
CREATE OR REPLACE VIEW vw_inventory_health_summary AS
SELECT
    w.warehouse_id,
    w.warehouse_name,
    w.region,
    p.category,
    COUNT(*)                                                   AS total_sku_wh_pairs,
    SUM(f.stockout_flag)                                       AS stockout_count,
    SUM(f.reorder_alert_flag)                                  AS reorder_alert_count,
    SUM(f.zero_sales_flag)                                     AS dead_stock_count,
    SUM(f.neg_stock_flag)                                      AS negative_stock_count,
    ROUND(SUM(f.inventory_value_inr), 2)                       AS total_inventory_value_inr,
    ROUND(SUM(f.shortfall_units * p.unit_cost_inr), 2)         AS shortfall_exposure_inr,
    ROUND(AVG(f.stock_cover_days), 1)                          AS avg_stock_cover_days
FROM fact_inventory_rop f
JOIN dim_warehouse w ON f.warehouse_id = w.warehouse_id
JOIN dim_product   p ON f.sku_id = p.sku_id
GROUP BY w.warehouse_id, w.warehouse_name, w.region, p.category;

-- 2. Prioritized Replenishment Queue (Accounts for Open POs)
CREATE OR REPLACE VIEW vw_stockout_and_reorder_queue AS
SELECT
    f.snapshot_date,
    f.sku_id,
    p.sku_name,
    p.category,
    p.abc_class,
    w.warehouse_id,
    w.warehouse_name,
    s.supplier_name,
    f.qty_on_hand_clean,
    f.qty_on_order,
    f.reorder_point_units,
    f.shortfall_units,
    GREATEST(0, f.shortfall_units - f.qty_on_order)            AS net_unfunded_shortfall,
    f.stock_cover_days,
    f.stock_status,
    ROUND(f.shortfall_units * p.unit_cost_inr, 2)              AS replenishment_cost_inr
FROM fact_inventory_rop f
JOIN dim_product   p ON f.sku_id = p.sku_id
JOIN dim_warehouse w ON f.warehouse_id = w.warehouse_id
JOIN dim_supplier  s ON p.supplier_id = s.supplier_id
WHERE f.reorder_alert_flag = 1 OR f.stockout_flag = 1;

-- 3. Supplier Lead-Time Variability & On-Time Performance View
CREATE OR REPLACE VIEW vw_supplier_lead_time_perf AS
SELECT
    s.supplier_id,
    s.supplier_name,
    s.nominal_lead_time_days,
    s.expected_lt_std_days,
    COUNT(po.po_number)                                        AS total_pos,
    ROUND(AVG(po.actual_lead_time_days), 2)                    AS actual_avg_lt_days,
    ROUND(STDDEV_SAMP(po.actual_lead_time_days), 2)            AS actual_lt_std_days,
    MAX(po.actual_lead_time_days)                              AS max_observed_lt_days,
    ROUND(
        100 * AVG(CASE WHEN po.actual_lead_time_days <= s.nominal_lead_time_days THEN 1 ELSE 0 END),
        1
    )                                                          AS on_time_pct,
    ROUND(100 * SUM(po.qty_received) / NULLIF(SUM(po.qty_ordered), 0), 2) AS qty_fill_rate_pct
FROM dim_supplier s
LEFT JOIN fact_po_receipts po ON s.supplier_id = po.supplier_id
GROUP BY s.supplier_id, s.supplier_name, s.nominal_lead_time_days, s.expected_lt_std_days;

-- ============================================================================
-- Operational Queries
-- ============================================================================

-- Q1: Top 10 Stock-Out / Reorder Alerts by Replenishment Cost (INR)
SELECT
    sku_id,
    sku_name,
    warehouse_id,
    abc_class,
    qty_on_hand_clean,
    qty_on_order,
    reorder_point_units,
    shortfall_units,
    net_unfunded_shortfall,
    replenishment_cost_inr
FROM vw_stockout_and_reorder_queue
ORDER BY replenishment_cost_inr DESC
FETCH FIRST 10 ROWS ONLY;

-- Q2: ABC Class vs Stock Status Matrix
SELECT
    p.abc_class,
    f.stock_status,
    COUNT(*)                              AS sku_wh_pairs,
    ROUND(SUM(f.inventory_value_inr), 2)  AS inventory_value_inr
FROM fact_inventory_rop f
JOIN dim_product p ON f.sku_id = p.sku_id
GROUP BY p.abc_class, f.stock_status
ORDER BY p.abc_class, sku_wh_pairs DESC;

-- Q3: Negative Stock Audit List
SELECT
    f.sku_id,
    p.sku_name,
    f.warehouse_id,
    f.raw_qty_on_hand,
    f.qty_reserved,
    f.qty_on_order,
    f.stock_status
FROM fact_inventory_rop f
JOIN dim_product p ON f.sku_id = p.sku_id
WHERE f.neg_stock_flag = 1
ORDER BY f.raw_qty_on_hand ASC;

-- Q4: Dead Stock Capital Tied Up (Zero Sales in 180 Days)
SELECT
    p.category,
    COUNT(*)                             AS dead_stock_pairs,
    SUM(f.qty_on_hand_clean)             AS trapped_units,
    ROUND(SUM(f.inventory_value_inr), 2) AS trapped_capital_inr
FROM fact_inventory_rop f
JOIN dim_product p ON f.sku_id = p.sku_id
WHERE f.zero_sales_flag = 1
GROUP BY p.category
ORDER BY trapped_capital_inr DESC;
