# Star Schema & Data Model

The analytical model follows a star-schema design centered on three fact tables (`fact_inventory_rop`, `fact_sales_daily`, `fact_po_receipts`) conformed to four dimensions (`dim_product`, `dim_warehouse`, `dim_supplier`, `dim_date`), plus an operational `stock_alert_log` table populated by the Oracle PL/SQL package `PKG_INVENTORY_ALERTS`.

```mermaid
erDiagram
    DIM_PRODUCT ||--o{ FACT_INVENTORY_ROP : "sku_id"
    DIM_WAREHOUSE ||--o{ FACT_INVENTORY_ROP : "warehouse_id"
    DIM_PRODUCT ||--o{ FACT_SALES_DAILY : "sku_id"
    DIM_WAREHOUSE ||--o{ FACT_SALES_DAILY : "warehouse_id"
    DIM_DATE ||--o{ FACT_SALES_DAILY : "txn_date -> date_key"
    DIM_PRODUCT ||--o{ FACT_PO_RECEIPTS : "sku_id"
    DIM_WAREHOUSE ||--o{ FACT_PO_RECEIPTS : "warehouse_id"
    DIM_SUPPLIER ||--o{ DIM_PRODUCT : "supplier_id"
    DIM_SUPPLIER ||--o{ FACT_PO_RECEIPTS : "supplier_id"
    DIM_PRODUCT ||--o{ STOCK_ALERT_LOG : "sku_id"
    DIM_WAREHOUSE ||--o{ STOCK_ALERT_LOG : "warehouse_id"

    DIM_PRODUCT {
        varchar2 sku_id PK
        varchar2 sku_name
        varchar2 category
        varchar2 supplier_id FK
        number unit_cost_inr
        varchar2 uom
        char abc_class
        char active_flag
    }

    DIM_WAREHOUSE {
        varchar2 warehouse_id PK
        varchar2 warehouse_name
        varchar2 region
    }

    DIM_SUPPLIER {
        varchar2 supplier_id PK
        varchar2 supplier_name
        number nominal_lead_time_days
        number expected_lt_std_days
        number contract_otif_target
        varchar2 payment_terms
    }

    DIM_DATE {
        date date_key PK
        number year_num
        varchar2 quarter_label
        number month_num
        varchar2 month_name
        number week_num
        varchar2 day_of_week
        number is_weekend
    }

    FACT_INVENTORY_ROP {
        date snapshot_date PK
        varchar2 sku_id PK
        varchar2 warehouse_id PK
        number raw_qty_on_hand
        number qty_on_hand_clean
        number neg_stock_flag
        number avg_daily_demand
        number demand_std_dev
        number avg_lead_time_days
        number lead_time_std_days
        number safety_stock_units
        number reorder_point_units
        number stock_cover_days
        number shortfall_units
        varchar2 stock_status
    }

    FACT_SALES_DAILY {
        varchar2 txn_id PK
        date txn_date FK
        varchar2 sku_id FK
        varchar2 warehouse_id FK
        number qty_sold
        number unit_price_inr
    }

    FACT_PO_RECEIPTS {
        varchar2 po_number PK
        varchar2 sku_id FK
        varchar2 supplier_id FK
        varchar2 warehouse_id FK
        date order_date
        date receipt_date
        number qty_ordered
        number qty_received
        number actual_lead_time_days
    }

    STOCK_ALERT_LOG {
        number alert_id PK
        timestamp alert_run_ts
        date snapshot_date
        varchar2 sku_id FK
        varchar2 warehouse_id FK
        varchar2 alert_severity
        number shortfall_units
        varchar2 alert_message
    }
```

## Table Grains
- `dim_product`: 60 rows (1 row per SKU).
- `dim_warehouse`: 4 rows (1 row per warehouse).
- `dim_supplier`: 12 rows (1 row per supplier).
- `dim_date`: 180 rows (`2026-06-19` to `2026-12-15`).
- `fact_inventory_rop`: 200 rows (1 row per active `(snapshot_date, sku_id, warehouse_id)` pair).
- `fact_sales_daily`: 24,365 rows (1 row per sales transaction).
- `fact_po_receipts`: 1,597 rows (1 row per purchase order receipt).
