# Demo Video Walkthrough Script (3-4 Minutes)

1. **0:00 - 0:40 | Problem & Architecture**
   - Show `docs/star_schema_diagram.md` and `docs/problem_statement_and_kpis.md`.
   - Explain the 4-warehouse, 60-SKU MRO inventory dataset, the 3 edge cases (zero-sale items, negative stock, lead-time variation), and the 95% service-level ROP formula.
2. **0:40 - 1:30 | Python Cleaning, ROP & 10-Item Hand Check**
   - Run `python/clean_and_calculate_rop.py` and `python/hand_check_10_items.py` in terminal.
   - Open `docs/hand_check_10_items.csv` and show exact 10/10 match between manual formula and pipeline output.
3. **1:30 - 2:20 | Oracle SQL & PL/SQL Stock-Alert Package**
   - Walk through `sql/01_ddl_tables.sql`, `sql/03_plsql_stock_alert_pkg.sql` (`PKG_INVENTORY_ALERTS.REFRESH_ROP_AND_ALERTS`), and `sql/04_views_and_queries.sql`.
   - Highlight how `STOCK_ALERT_LOG` separates `NEGATIVE_STOCK_AUDIT`, `CRITICAL_STOCKOUT`, `URGENT_REORDER`, and `DEAD_STOCK_REVIEW`.
4. **2:20 - 3:30 | Power BI Dashboard**
   - Open the Power BI report built from `powerbi/power_query_m_scripts.pq` and `powerbi/dax_measures.dax`.
   - Demonstrate slicers (`Region`, `Warehouse`, `Category`, `ABC Class`, `Stock Status`) and drill-down (`Category -> SKU`), pointing out `WH-CHN` stock-outs, `MRO-1034` shortfall exposure, and `SUP-106` lead-time variance.
