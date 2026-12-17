# Data Quality Report

**Snapshot Date:** `2026-12-15` | **Analysis Window:** 180 days (`2026-06-19` to `2026-12-15`) | **Source Summary:** `data/processed/data_quality_summary.json`

## 1. Cleaning & Anomaly Summary

| Dataset | Raw Rows | Issue Detected | Count | Resolution Applied | Clean Rows |
| :--- | ---: | :--- | ---: | :--- | ---: |
| `products_raw.csv` | 60 | Inconsistent category casing/whitespace | 6 | Normalized via strip + title-case mapping | 60 |
| `products_raw.csv` | 60 | Missing `unit_cost_inr` | 2 | Imputed using category median unit cost | 60 |
| `sales_transactions_raw.csv` | 24,367 | Unparseable `txn_date` | 1 | Dropped invalid date row | 24,365 |
| `sales_transactions_raw.csv` | 24,367 | Future `txn_date` (> `2026-12-15`) | 1 | Dropped future-dated row | 24,365 |
| `inventory_snapshot_raw.csv` | 203 | Duplicate `(snapshot_date, sku_id, warehouse_id)` | 3 | Deduplicated keeping first occurrence | 200 |
| `inventory_snapshot_raw.csv` | 203 | Negative `qty_on_hand` | 6 | Preserved in `raw_qty_on_hand`, set `neg_stock_flag = 1`, clamped `qty_on_hand_clean = 0` | 200 |

## 2. Edge-Case Verification

### Negative Stock Items (6 Rows)
All 6 negative ERP balances were clamped to `0` for operational stock-cover and shortfall math while remaining flagged for cycle-count reconciliation:
- `MRO-1011` (`WH-PUN`): raw `-11` -> clean `0` (`Stock-Out`)
- `MRO-1017` (`WH-CHN`): raw `-3` -> clean `0` (`Stock-Out`)
- `MRO-1020` (`WH-CHN`): raw `-2` -> clean `0` (`Stock-Out`)
- `MRO-1023` (`WH-CHN`): raw `-7` -> clean `0` (`Stock-Out`)
- `MRO-1024` (`WH-BLR`): raw `-1` -> clean `0` (`Stock-Out`)
- `MRO-1057` (`WH-DEL`): raw `-5` -> clean `0` (`Stock-Out`)

### Zero-Sales Items (26 SKU-Warehouse Pairs)
- **25 pairs** have positive on-hand stock and zero sales in 180 days -> classified as `Dead Stock` (`reorder_alert_flag = 0`, `stock_cover_days = NULL`).
- **1 pair** has both zero on-hand stock and zero sales in 180 days -> classified as `Stock-Out` (`stockout_flag = 1`, `reorder_alert_flag = 0`).

### 10-Item Manual Hand-Check (`docs/hand_check_10_items.csv`)
`python/hand_check_10_items.py` independently recomputes safety stock, ROP, and stock cover days for 10 representative items across `Stock-Out`, `Reorder Needed`, `Healthy`, `Dead Stock`, and negative stock. All 10 items matched the pipeline output with 0 unit difference.
