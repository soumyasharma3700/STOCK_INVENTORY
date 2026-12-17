# Power BI Dashboard Build & `.pbix` Export Guide

## Build in Power BI Desktop Using Provided Scripts
1. Open **Power BI Desktop** (v2.161 / Dec 2026) -> **Blank report**.
2. Go to **Transform Data -> Manage Parameters -> New Parameter**:
   - Name: `pDataFolder`
   - Type: `Text`
   - Current Value: `C:\Users\soumy\.gemini\antigravity\scratch\inventory-stockout-analysis\data\processed\`
3. Open **Advanced Editor** for 7 blank queries and paste each table block from `powerbi/power_query_m_scripts.pq`:
   - `dim_date`
   - `dim_warehouse`
   - `dim_supplier`
   - `dim_product`
   - `fact_inventory_rop`
   - `fact_sales_daily`
   - `fact_po_receipts`
4. Click **Close & Apply**.
5. In **Model view**, verify the Star Schema relationships (all Many-to-One, Single direction):
   - `dim_date[date_key]` -> `fact_sales_daily[txn_date]`
   - `dim_product[sku_id]` -> `fact_inventory_rop[sku_id]`, `fact_sales_daily[sku_id]`, `fact_po_receipts[sku_id]`
   - `dim_warehouse[warehouse_id]` -> `fact_inventory_rop[warehouse_id]`, `fact_sales_daily[warehouse_id]`, `fact_po_receipts[warehouse_id]`
   - `dim_supplier[supplier_id]` -> `dim_product[supplier_id]`, `fact_po_receipts[supplier_id]`
6. Create a `_Measures` table and add the measures from `powerbi/dax_measures.dax`.
7. Import `powerbi/theme_supply_chain.json` via **View -> Themes -> Browse for themes**.

## Recommended 3-Page Report Layout (Slicers & Drill-Down)
- **Global Slicers** (top/left panel on all pages): `dim_warehouse[region]`, `dim_warehouse[warehouse_name]`, `dim_product[category]`, `dim_product[abc_class]`, `fact_inventory_rop[stock_status]`.
- **Page 1 — Executive Inventory & Stock-Out Overview**:
  - KPI Cards: `Total SKU-Warehouse Pairs` (200), `Stock-Out Items` (34), `Stock-Out Rate %` (17.0%), `Reorder Alert Items` (100), `Total Inventory Value (INR)` (1.17 Cr), `Shortfall Exposure (INR)` (23.72 L).
  - Stacked Bar Chart: `Stock Status` breakdown by `Warehouse` (drill-down: `Region -> Warehouse`).
  - Matrix / Heatmap: `Category` x `ABC Class` showing `Stock-Out Items` and `Shortfall Exposure (INR)`.
- **Page 2 — Reorder Point & Stock Cover Days**:
  - Scatter / Bubble Chart: `Avg Daily Demand` (X) vs `Stock Cover Days` (Y), colored by `Stock Status`.
  - Replenishment Action Table: `sku_id`, `sku_name`, `warehouse_name`, `qty_on_hand_clean`, `reorder_point_units`, `qty_on_order`, `shortfall_units`, `Net Unfunded Shortfall Units`, `stock_cover_days`.
  - Drill-down Bar Chart: `Category -> SKU` by `Total Shortfall Units`.
- **Page 3 — Supplier Lead-Time & Data Quality Audit**:
  - Clustered Bar Chart: `Actual Avg Lead Time (Days)` vs `Nominal Avg Lead Time (Days)` by `supplier_name`.
  - Table: `Negative Stock Audit Items` (`neg_stock_flag = 1`, 6 items) and `Dead Stock Items` (`zero_sales_flag = 1`, 26 pairs / 25 Dead Stock + 1 Stock-Out with 0 sales).
