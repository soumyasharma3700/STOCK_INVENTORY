# Inventory & Stock-Out Analysis

End-to-end supply chain analytics project covering Python data cleaning and reorder-point (ROP) modeling, Oracle SQL/PL/SQL alerting, and Power BI KPI reporting for a 4-warehouse, 60-SKU industrial MRO distributor.

## Project Structure

```
inventory-stockout-analysis/
├── data/
│   ├── raw/                        # Raw ERP extracts (products, sales, inventory, PO receipts, suppliers, warehouses)
│   └── processed/                  # Cleaned star-schema CSVs & data_quality_summary.json
├── python/
│   ├── generate_raw_data.py        # Reproducible raw dataset generator (seed=42)
│   ├── clean_and_calculate_rop.py  # Cleaning pipeline, 180-day demand stats, ROP & status classification
│   └── hand_check_10_items.py      # Independent 10-item formula verification
├── sql/
│   ├── 01_ddl_tables.sql           # Oracle 19c+ star-schema DDL + STOCK_ALERT_LOG
│   ├── 02_load_data.sql            # Oracle SQLcl / external-dir load & validation queries
│   ├── 03_plsql_stock_alert_pkg.sql# PL/SQL package PKG_INVENTORY_ALERTS
│   └── 04_views_and_queries.sql    # Analytical views & operational SQL queries
├── powerbi/
│   ├── dax_measures.dax            # DAX measure library (KPIs, Stock Cover, Shortfall, OTIF)
│   ├── power_query_m_scripts.pq    # Parameterized Power Query M scripts
│   ├── theme_supply_chain.json     # Report color theme
│   └── BUILD_PBIX_GUIDE.md         # Step-by-step instructions to build & save .pbix in Power BI Desktop
└── docs/
    ├── problem_statement_and_kpis.md
    ├── star_schema_diagram.md
    ├── data_quality_report.md
    ├── insights_summary.md
    ├── hand_check_10_items.csv
    └── demo_script.md
```

## Key Results (`2026-12-15` Snapshot)
- **Scope:** 200 SKU-warehouse pairs, 24,365 clean sales rows (180-day window), 1,597 PO receipts.
- **Stock-Outs:** 34 pairs (17.0%), including 6 negative-stock ERP anomalies clamped to `0` and flagged for audit.
- **Reorder Alerts:** 100 pairs at or below ROP (`1,840` shortfall units; `INR 2,372,075.29` replenishment exposure).
- **Dead Stock:** 25 zero-sale pairs holding `INR 1,950,368.42` in trapped working capital.
- **Verification:** 10/10 sample items in `docs/hand_check_10_items.csv` match the automated ROP and Stock Cover Days calculations exactly.

## Quick Start

### 1. Run the Python Pipeline & Hand-Check
```powershell
python python/clean_and_calculate_rop.py
python python/hand_check_10_items.py
```

### 2. Deploy Oracle Schema & PL/SQL Package
Run the scripts in `sql/` in order (`01_ddl_tables.sql` -> `02_load_data.sql` -> `03_plsql_stock_alert_pkg.sql` -> `04_views_and_queries.sql`), then execute:
```sql
SET SERVEROUTPUT ON;
EXEC pkg_inventory_alerts.refresh_rop_and_alerts(DATE '2026-12-15');
```

### 3. Build the Power BI Report (`.pbix`)
Follow `powerbi/BUILD_PBIX_GUIDE.md` using `powerbi/power_query_m_scripts.pq`, `powerbi/dax_measures.dax`, and `powerbi/theme_supply_chain.json` in Power BI Desktop, then save as `powerbi/Inventory_Stockout_Analysis.pbix`.
