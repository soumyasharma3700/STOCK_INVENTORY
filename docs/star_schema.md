# Data Model (Star Schema)

The model separates descriptive master tables (`dim_*`) from transaction and snapshot tables (`fact_*`). `fact_inventory_rop` sits at the grain of one row per `(snapshot_date, sku_id, warehouse_id)` as of `2026-12-15`.

```mermaid
erDiagram
    dim_supplier ||--o{ dim_product : supplies
    dim_product ||--o{ fact_inventory_rop : stocked_as
    dim_warehouse ||--o{ fact_inventory_rop : holds
    dim_product ||--o{ fact_sales_daily : sold_in
    dim_warehouse ||--o{ fact_sales_daily : fulfills
    dim_date ||--o{ fact_sales_daily : occurs_on
    dim_product ||--o{ fact_po_receipts : ordered_in
    dim_warehouse ||--o{ fact_po_receipts : receives

    dim_product {
        string sku_id PK
        string sku_name
        string category
        string supplier_id FK
        float unit_cost_inr
        string abc_class
    }
    dim_warehouse {
        string warehouse_id PK
        string warehouse_name
        string region
    }
    dim_supplier {
        string supplier_id PK
        string supplier_name
        int nominal_lead_time_days
    }
    dim_date {
        date date_key PK
        string month_name
        string quarter
        int is_weekend
    }
    fact_inventory_rop {
        date snapshot_date
        string sku_id FK
        string warehouse_id FK
        int raw_qty_on_hand
        int qty_on_hand_clean
        int reorder_point_units
        float stock_cover_days
        string stock_status
    }
```
