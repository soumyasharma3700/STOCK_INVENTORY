# Inventory and Stock-Out Analysis

End-to-end inventory health, reorder-point modeling, and stock-out alerting across four regional MRO warehouses (`WH-BLR`, `WH-PUN`, `WH-DEL`, `WH-CHN`).

## Project Layout

```text
inventory-stockout-analysis/
├── data/
│   ├── raw/                  # Raw ERP-style CSV exports with injected anomalies
│   └── processed/            # Clean star-schema tables + data_quality_summary.json
├── python/
│   ├── generate_raw_data.py  # Reproducible raw dataset generator
│   ├── clean_and_calculate_rop.py  # Cleaning, demand/LT stats, safety stock & ROP
│   ├── hand_check_10_items.py      # Independent 10-item formula verification
│   └── build_pbip.py         # Generates the Power BI Project (.pbip)
├── sql/
│   ├── 01_ddl_star_schema.sql      # Oracle star-schema DDL + stock_alert_log
│   ├── 02_load_data.sql            # SQL*Loader notes & post-load sanity checks
│   ├── 03_views_and_queries.sql    # KPI, reorder-action, and lead-time views
│   └── 04_plsql_stock_alert_proc.sql # PL/SQL procedure prc_generate_stock_alerts
├── powerbi/
│   ├── InventoryStockOut.pbip      # Power BI Project (SemanticModel + Report)
│   ├── InventoryStockOut.SemanticModel/
│   └── InventoryStockOut.Report/
└── docs/
    ├── problem_and_kpis.md
    ├── star_schema.md
    ├── data_quality_report.md
    ├── insights_summary.md
    └── hand_check_10_items.csv
```

## Running the Pipeline

1. **Python cleaning & ROP calculation**
   ```powershell
   python python/clean_and_calculate_rop.py
   python python/hand_check_10_items.py
   ```
   Outputs clean star-schema CSVs to `data/processed/` and verifies 10 sample items against the manual safety-stock and ROP formula.

2. **Oracle SQL & PL/SQL**
   Run `sql/01_ddl_star_schema.sql` in Oracle, load the CSVs from `data/processed/`, then run `sql/03_views_and_queries.sql` and `sql/04_plsql_stock_alert_proc.sql`. Execute `EXEC prc_generate_stock_alerts(DATE '2026-12-15', 'Y');` to populate `stock_alert_log`.

3. **Power BI Dashboard**
   Open `powerbi/InventoryStockOut.pbip` in Power BI Desktop (`2.161+`), click **Refresh** if prompted to load `data/processed/*.csv`, and optionally use **File -> Save as -> .pbix** to export a single-file `.pbix` binary.

   Pages included:
   - **Executive Overview**: KPI cards, warehouse/category/ABC/status slicers, category-to-SKU drill-down chart, and actionable alert table.
   - **Reorder Point & Cover**: Stock cover days by category, replenishment cost by warehouse, and full ROP detail table.
   - **Supplier Lead Time & Demand**: Actual vs nominal supplier lead times, on-time PO %, and month-to-day demand drill-down.
