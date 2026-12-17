-- ============================================================================
-- 03_plsql_stock_alert_pkg.sql
-- PL/SQL Package to compute Reorder Points, classify inventory status,
-- and generate prioritized stock-out / reorder / negative-stock alerts.
-- ============================================================================

CREATE OR REPLACE PACKAGE pkg_inventory_alerts AS
    c_default_z_score   CONSTANT NUMBER := 1.65; -- 95% cycle service level
    c_window_days       CONSTANT NUMBER := 180;
    c_overstock_days    CONSTANT NUMBER := 90;

    PROCEDURE refresh_rop_and_alerts (
        p_snapshot_date IN DATE,
        p_z_score       IN NUMBER DEFAULT c_default_z_score
    );
END pkg_inventory_alerts;
/

CREATE OR REPLACE PACKAGE BODY pkg_inventory_alerts AS

    PROCEDURE refresh_rop_and_alerts (
        p_snapshot_date IN DATE,
        p_z_score       IN NUMBER DEFAULT c_default_z_score
    ) IS
        v_start_date       DATE := p_snapshot_date - (c_window_days - 1);
        v_alerts_inserted  NUMBER := 0;
        v_rows_updated     NUMBER := 0;
    BEGIN
        -- 1. Recompute demand, lead-time variability, safety stock, and ROP
        --    Includes zero-sale days across the full 180-day window.
        MERGE INTO fact_inventory_rop tgt
        USING (
            WITH date_grid AS (
                SELECT date_key
                FROM dim_date
                WHERE date_key BETWEEN v_start_date AND p_snapshot_date
            ),
            sku_wh_pairs AS (
                SELECT DISTINCT
                    i.snapshot_date,
                    i.sku_id,
                    i.warehouse_id,
                    i.raw_qty_on_hand,
                    GREATEST(i.raw_qty_on_hand, 0) AS qty_on_hand_clean,
                    CASE WHEN i.raw_qty_on_hand < 0 THEN 1 ELSE 0 END AS neg_stock_flag,
                    p.supplier_id,
                    p.unit_cost_inr,
                    s.nominal_lead_time_days,
                    s.expected_lt_std_days
                FROM fact_inventory_rop i
                JOIN dim_product p   ON i.sku_id = p.sku_id
                JOIN dim_supplier s  ON p.supplier_id = s.supplier_id
                WHERE i.snapshot_date = p_snapshot_date
            ),
            daily_sales AS (
                SELECT
                    sku_id,
                    warehouse_id,
                    txn_date,
                    SUM(qty_sold) AS daily_qty
                FROM fact_sales_daily
                WHERE txn_date BETWEEN v_start_date AND p_snapshot_date
                GROUP BY sku_id, warehouse_id, txn_date
            ),
            demand_stats AS (
                SELECT
                    sw.sku_id,
                    sw.warehouse_id,
                    NVL(SUM(ds.daily_qty), 0) AS total_units_sold_180d,
                    SUM(CASE WHEN NVL(ds.daily_qty, 0) > 0 THEN 1 ELSE 0 END) AS active_sale_days,
                    ROUND(AVG(NVL(ds.daily_qty, 0)), 4) AS avg_daily_demand,
                    ROUND(STDDEV_SAMP(NVL(ds.daily_qty, 0)), 4) AS demand_std_dev
                FROM sku_wh_pairs sw
                CROSS JOIN date_grid dg
                LEFT JOIN daily_sales ds
                    ON ds.sku_id = sw.sku_id
                   AND ds.warehouse_id = sw.warehouse_id
                   AND ds.txn_date = dg.date_key
                GROUP BY sw.sku_id, sw.warehouse_id
            ),
            lt_stats AS (
                SELECT
                    sku_id,
                    warehouse_id,
                    COUNT(*) AS po_count,
                    ROUND(AVG(actual_lead_time_days), 4) AS avg_lt,
                    ROUND(NVL(STDDEV_SAMP(actual_lead_time_days), 0), 4) AS std_lt
                FROM fact_po_receipts
                GROUP BY sku_id, warehouse_id
            ),
            calc AS (
                SELECT
                    sw.snapshot_date,
                    sw.sku_id,
                    sw.warehouse_id,
                    sw.qty_on_hand_clean,
                    sw.neg_stock_flag,
                    sw.unit_cost_inr,
                    d.total_units_sold_180d,
                    d.active_sale_days,
                    d.avg_daily_demand,
                    NVL(d.demand_std_dev, 0) AS demand_std_dev,
                    NVL(l.po_count, 0) AS po_count,
                    NVL(l.avg_lt, sw.nominal_lead_time_days) AS avg_lead_time_days,
                    NVL(l.std_lt, sw.expected_lt_std_days) AS lead_time_std_days
                FROM sku_wh_pairs sw
                JOIN demand_stats d
                    ON d.sku_id = sw.sku_id AND d.warehouse_id = sw.warehouse_id
                LEFT JOIN lt_stats l
                    ON l.sku_id = sw.sku_id AND l.warehouse_id = sw.warehouse_id
            ),
            rop_calc AS (
                SELECT
                    c.*,
                    ROUND(
                        p_z_score * SQRT(
                            (c.avg_lead_time_days * POWER(c.demand_std_dev, 2)) +
                            (POWER(c.avg_daily_demand, 2) * POWER(c.lead_time_std_days, 2))
                        ), 2
                    ) AS ss_exact
                FROM calc c
            )
            SELECT
                r.*,
                CEIL(r.ss_exact) AS ss_units,
                ROUND(r.avg_daily_demand * r.avg_lead_time_days + r.ss_exact, 2) AS rop_exact,
                CEIL(r.avg_daily_demand * r.avg_lead_time_days + r.ss_exact) AS rop_units,
                CASE WHEN r.total_units_sold_180d = 0 THEN 1 ELSE 0 END AS zero_sales_flag,
                CASE WHEN r.qty_on_hand_clean = 0 THEN 1 ELSE 0 END AS stockout_flag,
                CASE
                    WHEN r.avg_daily_demand > 0
                    THEN ROUND(r.qty_on_hand_clean / r.avg_daily_demand, 1)
                    ELSE NULL
                END AS stock_cover_days
            FROM rop_calc r
        ) src
        ON (
            tgt.snapshot_date = src.snapshot_date
            AND tgt.sku_id = src.sku_id
            AND tgt.warehouse_id = src.warehouse_id
        )
        WHEN MATCHED THEN UPDATE SET
            tgt.qty_on_hand_clean     = src.qty_on_hand_clean,
            tgt.neg_stock_flag        = src.neg_stock_flag,
            tgt.total_units_sold_180d = src.total_units_sold_180d,
            tgt.active_sale_days      = src.active_sale_days,
            tgt.avg_daily_demand      = src.avg_daily_demand,
            tgt.demand_std_dev        = src.demand_std_dev,
            tgt.po_count              = src.po_count,
            tgt.avg_lead_time_days    = src.avg_lead_time_days,
            tgt.lead_time_std_days    = src.lead_time_std_days,
            tgt.safety_stock_exact    = src.ss_exact,
            tgt.safety_stock_units    = src.ss_units,
            tgt.rop_exact             = src.rop_exact,
            tgt.reorder_point_units   = src.rop_units,
            tgt.zero_sales_flag       = src.zero_sales_flag,
            tgt.stockout_flag         = src.stockout_flag,
            tgt.stock_cover_days      = src.stock_cover_days,
            tgt.reorder_alert_flag    = CASE
                WHEN src.zero_sales_flag = 0 AND src.qty_on_hand_clean <= src.rop_units THEN 1
                ELSE 0
            END,
            tgt.inventory_value_inr   = ROUND(src.qty_on_hand_clean * src.unit_cost_inr, 2),
            tgt.shortfall_units       = CASE
                WHEN src.zero_sales_flag = 0 AND src.qty_on_hand_clean <= src.rop_units
                THEN GREATEST(0, src.rop_units - src.qty_on_hand_clean)
                ELSE 0
            END,
            tgt.stock_status          = CASE
                WHEN src.stockout_flag = 1 THEN 'Stock-Out'
                WHEN src.zero_sales_flag = 1 THEN 'Dead Stock'
                WHEN src.qty_on_hand_clean <= src.rop_units THEN 'Reorder Needed'
                WHEN src.stock_cover_days > c_overstock_days THEN 'Overstock'
                ELSE 'Healthy'
            END;

        v_rows_updated := SQL%ROWCOUNT;

        -- 2. Clear prior alerts for this snapshot_date so procedure is re-runnable
        DELETE FROM stock_alert_log
        WHERE snapshot_date = p_snapshot_date;

        -- 3. Insert prioritized operational alerts
        INSERT INTO stock_alert_log (
            snapshot_date, sku_id, warehouse_id, alert_severity,
            raw_qty_on_hand, qty_on_hand_clean, reorder_point_units,
            shortfall_units, stock_cover_days, alert_message
        )
        SELECT
            f.snapshot_date,
            f.sku_id,
            f.warehouse_id,
            CASE
                WHEN f.neg_stock_flag = 1 THEN 'NEGATIVE_STOCK_AUDIT'
                WHEN f.stockout_flag = 1  THEN 'CRITICAL_STOCKOUT'
                WHEN f.reorder_alert_flag = 1 THEN 'URGENT_REORDER'
                WHEN f.zero_sales_flag = 1 THEN 'DEAD_STOCK_REVIEW'
            END AS alert_severity,
            f.raw_qty_on_hand,
            f.qty_on_hand_clean,
            f.reorder_point_units,
            f.shortfall_units,
            f.stock_cover_days,
            CASE
                WHEN f.neg_stock_flag = 1 THEN
                    'Negative ERP balance (' || f.raw_qty_on_hand || '); cycle count & goods-receipt reconciliation required.'
                WHEN f.stockout_flag = 1 THEN
                    'Zero on-hand stock. Immediate replenishment of ' || f.shortfall_units || ' units needed (ROP: ' || f.reorder_point_units || ').'
                WHEN f.reorder_alert_flag = 1 THEN
                    'On-hand (' || f.qty_on_hand_clean || ') at/below ROP (' || f.reorder_point_units || '). Cover: ' || NVL(TO_CHAR(f.stock_cover_days), '0') || ' days.'
                WHEN f.zero_sales_flag = 1 THEN
                    'Zero sales in 180d with ' || f.qty_on_hand_clean || ' units on hand. Review for transfer or write-down.'
            END AS alert_message
        FROM fact_inventory_rop f
        WHERE f.snapshot_date = p_snapshot_date
          AND (
              f.neg_stock_flag = 1
              OR f.stockout_flag = 1
              OR f.reorder_alert_flag = 1
              OR f.zero_sales_flag = 1
          );

        v_alerts_inserted := SQL%ROWCOUNT;
        COMMIT;

        DBMS_OUTPUT.PUT_LINE(
            'PKG_INVENTORY_ALERTS completed for ' || TO_CHAR(p_snapshot_date, 'YYYY-MM-DD') ||
            ' | Rows updated: ' || v_rows_updated ||
            ' | Alerts logged: ' || v_alerts_inserted
        );
    EXCEPTION
        WHEN OTHERS THEN
            ROLLBACK;
            DBMS_OUTPUT.PUT_LINE('Error in refresh_rop_and_alerts: ' || SQLERRM);
            RAISE;
    END refresh_rop_and_alerts;

END pkg_inventory_alerts;
/

-- Example execution:
-- SET SERVEROUTPUT ON;
-- EXEC pkg_inventory_alerts.refresh_rop_and_alerts(DATE '2026-12-15');
