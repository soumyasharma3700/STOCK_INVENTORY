# Data Quality Report

Snapshot date: `2026-12-15` (180-day sales window: `2026-06-19` to `2026-12-15`)

## Checks and Fixes Applied

| Dataset | Issue Found | Rows Affected | Resolution |
| --- | --- | ---: | --- |
| `products_raw.csv` | Inconsistent category casing / trailing spaces (e.g. `fasteners `, `BEARINGS`) | 6 | Trimmed whitespace and normalized to title case. |
| `products_raw.csv` | Missing `unit_cost_inr` | 2 | Imputed using the category median unit cost. |
| `sales_transactions_raw.csv` | Unparseable date string (`invalid-date`) | 1 | Dropped during cleaning (`24,367` raw -> `24,365` clean). |
| `sales_transactions_raw.csv` | Future-dated transaction (`2027-03-10`) | 1 | Dropped as out-of-window record. |
| `inventory_snapshot_raw.csv` | Duplicate `(snapshot_date, sku_id, warehouse_id)` rows | 3 | Deduplicated keeping first record (`203` raw -> `200` clean). |
| `inventory_snapshot_raw.csv` | Negative `qty_on_hand` balances (`-1` to `-11` units) | 6 | Preserved in `raw_qty_on_hand`, flagged with `neg_stock_flag = 1`, clamped to `0` for cover calculations, and routed to `AUDIT` in PL/SQL. |
| `fact_inventory_rop.csv` | Zero-sales SKU-warehouse pairs over 180 days | 26 | Flagged with `zero_sales_flag = 1`; `stock_cover_days` left null instead of dividing by zero. |

## Hand-Check Verification

Ten sample SKU-warehouse combinations (covering Stock-Out, Reorder Needed, Healthy, Dead Stock, and Negative Stock) were recalculated independently in `python/hand_check_10_items.py` and saved to `docs/hand_check_10_items.csv`. All 10 matched the pipeline `reorder_point_units` and `stock_cover_days` exactly.
