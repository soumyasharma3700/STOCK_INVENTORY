-- ============================================================================
-- 01_ddl_tables.sql
-- Oracle 19c+ Star Schema DDL for Inventory & Stock-Out Analysis
-- ============================================================================

-- Idempotent cleanup
BEGIN
    FOR t IN (
        SELECT table_name FROM user_tables
        WHERE table_name IN (
            'STOCK_ALERT_LOG', 'FACT_INVENTORY_ROP', 'FACT_PO_RECEIPTS',
            'FACT_SALES_DAILY', 'DIM_PRODUCT', 'DIM_SUPPLIER',
            'DIM_WAREHOUSE', 'DIM_DATE'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- ----------------------------------------------------------------------------
-- Dimension: Date
-- ----------------------------------------------------------------------------
CREATE TABLE dim_date (
    date_key      DATE          NOT NULL,
    year_num      NUMBER(4)     NOT NULL,
    quarter_label VARCHAR2(2)   NOT NULL,
    month_num     NUMBER(2)     NOT NULL,
    month_name    VARCHAR2(10)  NOT NULL,
    week_num      NUMBER(2)     NOT NULL,
    day_of_week   VARCHAR2(3)   NOT NULL,
    is_weekend    NUMBER(1)     DEFAULT 0 NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT chk_dim_date_wknd CHECK (is_weekend IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- Dimension: Warehouse
-- ----------------------------------------------------------------------------
CREATE TABLE dim_warehouse (
    warehouse_id   VARCHAR2(10)  NOT NULL,
    warehouse_name VARCHAR2(60)  NOT NULL,
    region         VARCHAR2(20)  NOT NULL,
    CONSTRAINT pk_dim_warehouse PRIMARY KEY (warehouse_id)
);

-- ----------------------------------------------------------------------------
-- Dimension: Supplier
-- ----------------------------------------------------------------------------
CREATE TABLE dim_supplier (
    supplier_id            VARCHAR2(10)  NOT NULL,
    supplier_name          VARCHAR2(80)  NOT NULL,
    nominal_lead_time_days NUMBER(5,2)   NOT NULL,
    expected_lt_std_days   NUMBER(5,2)   NOT NULL,
    contract_otif_target   NUMBER(4,2)   NOT NULL,
    payment_terms          VARCHAR2(20)  NOT NULL,
    CONSTRAINT pk_dim_supplier PRIMARY KEY (supplier_id),
    CONSTRAINT chk_sup_lt CHECK (nominal_lead_time_days > 0 AND expected_lt_std_days >= 0)
);

-- ----------------------------------------------------------------------------
-- Dimension: Product
-- ----------------------------------------------------------------------------
CREATE TABLE dim_product (
    sku_id        VARCHAR2(15)   NOT NULL,
    sku_name      VARCHAR2(120)  NOT NULL,
    category      VARCHAR2(40)   NOT NULL,
    supplier_id   VARCHAR2(10)   NOT NULL,
    unit_cost_inr NUMBER(12,2)   NOT NULL,
    uom           VARCHAR2(10)   NOT NULL,
    abc_class     CHAR(1)        NOT NULL,
    active_flag   CHAR(1)        DEFAULT 'Y' NOT NULL,
    CONSTRAINT pk_dim_product PRIMARY KEY (sku_id),
    CONSTRAINT fk_prod_supplier FOREIGN KEY (supplier_id) REFERENCES dim_supplier (supplier_id),
    CONSTRAINT chk_prod_cost CHECK (unit_cost_inr >= 0),
    CONSTRAINT chk_prod_abc CHECK (abc_class IN ('A', 'B', 'C')),
    CONSTRAINT chk_prod_active CHECK (active_flag IN ('Y', 'N'))
);

-- ----------------------------------------------------------------------------
-- Fact: Daily Sales Transactions
-- ----------------------------------------------------------------------------
CREATE TABLE fact_sales_daily (
    txn_id         VARCHAR2(20)  NOT NULL,
    txn_date       DATE          NOT NULL,
    sku_id         VARCHAR2(15)  NOT NULL,
    warehouse_id   VARCHAR2(10)  NOT NULL,
    qty_sold       NUMBER(10,2)  NOT NULL,
    unit_price_inr NUMBER(12,2)  NOT NULL,
    CONSTRAINT pk_fact_sales PRIMARY KEY (txn_id),
    CONSTRAINT fk_sales_date FOREIGN KEY (txn_date) REFERENCES dim_date (date_key),
    CONSTRAINT fk_sales_sku FOREIGN KEY (sku_id) REFERENCES dim_product (sku_id),
    CONSTRAINT fk_sales_wh FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse (warehouse_id),
    CONSTRAINT chk_sales_qty CHECK (qty_sold >= 0)
);

CREATE INDEX idx_sales_sku_wh_date ON fact_sales_daily (sku_id, warehouse_id, txn_date);

-- ----------------------------------------------------------------------------
-- Fact: Purchase Order Receipts (Lead-Time History)
-- ----------------------------------------------------------------------------
CREATE TABLE fact_po_receipts (
    po_number             VARCHAR2(20)  NOT NULL,
    sku_id                VARCHAR2(15)  NOT NULL,
    supplier_id           VARCHAR2(10)  NOT NULL,
    warehouse_id          VARCHAR2(10)  NOT NULL,
    order_date            DATE          NOT NULL,
    receipt_date          DATE          NOT NULL,
    qty_ordered           NUMBER(10)    NOT NULL,
    qty_received          NUMBER(10)    NOT NULL,
    actual_lead_time_days NUMBER(5)     NOT NULL,
    CONSTRAINT pk_fact_po PRIMARY KEY (po_number),
    CONSTRAINT fk_po_sku FOREIGN KEY (sku_id) REFERENCES dim_product (sku_id),
    CONSTRAINT fk_po_sup FOREIGN KEY (supplier_id) REFERENCES dim_supplier (supplier_id),
    CONSTRAINT fk_po_wh FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse (warehouse_id),
    CONSTRAINT chk_po_dates CHECK (receipt_date >= order_date),
    CONSTRAINT chk_po_lt CHECK (actual_lead_time_days >= 0)
);

CREATE INDEX idx_po_sku_wh ON fact_po_receipts (sku_id, warehouse_id);

-- ----------------------------------------------------------------------------
-- Fact: Inventory Snapshot & Reorder Point
-- ----------------------------------------------------------------------------
CREATE TABLE fact_inventory_rop (
    snapshot_date         DATE          NOT NULL,
    sku_id                VARCHAR2(15)  NOT NULL,
    warehouse_id          VARCHAR2(10)  NOT NULL,
    raw_qty_on_hand       NUMBER(10)    NOT NULL,
    qty_on_hand_clean     NUMBER(10)    NOT NULL,
    qty_reserved          NUMBER(10)    DEFAULT 0 NOT NULL,
    qty_on_order          NUMBER(10)    DEFAULT 0 NOT NULL,
    neg_stock_flag        NUMBER(1)     DEFAULT 0 NOT NULL,
    total_units_sold_180d NUMBER(12,2)  DEFAULT 0 NOT NULL,
    active_sale_days      NUMBER(4)     DEFAULT 0 NOT NULL,
    avg_daily_demand      NUMBER(10,4)  DEFAULT 0 NOT NULL,
    demand_std_dev        NUMBER(10,4)  DEFAULT 0 NOT NULL,
    po_count              NUMBER(5)     DEFAULT 0 NOT NULL,
    avg_lead_time_days    NUMBER(8,4)   NOT NULL,
    lead_time_std_days    NUMBER(8,4)   NOT NULL,
    safety_stock_exact    NUMBER(10,2)  NOT NULL,
    safety_stock_units    NUMBER(10)    NOT NULL,
    rop_exact             NUMBER(10,2)  NOT NULL,
    reorder_point_units   NUMBER(10)    NOT NULL,
    zero_sales_flag       NUMBER(1)     DEFAULT 0 NOT NULL,
    stockout_flag         NUMBER(1)     DEFAULT 0 NOT NULL,
    stock_cover_days      NUMBER(10,1),
    reorder_alert_flag    NUMBER(1)     DEFAULT 0 NOT NULL,
    inventory_value_inr   NUMBER(14,2)  DEFAULT 0 NOT NULL,
    shortfall_units       NUMBER(10)    DEFAULT 0 NOT NULL,
    stock_status          VARCHAR2(20)  NOT NULL,
    CONSTRAINT pk_fact_inv_rop PRIMARY KEY (snapshot_date, sku_id, warehouse_id),
    CONSTRAINT fk_inv_sku FOREIGN KEY (sku_id) REFERENCES dim_product (sku_id),
    CONSTRAINT fk_inv_wh FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse (warehouse_id),
    CONSTRAINT chk_inv_clean_qty CHECK (qty_on_hand_clean >= 0),
    CONSTRAINT chk_inv_status CHECK (
        stock_status IN ('Stock-Out', 'Reorder Needed', 'Healthy', 'Overstock', 'Dead Stock')
    )
);

-- ----------------------------------------------------------------------------
-- Operational Table: Stock Alert Log (Populated by PL/SQL Package)
-- ----------------------------------------------------------------------------
CREATE TABLE stock_alert_log (
    alert_id            NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    alert_run_ts        TIMESTAMP     DEFAULT SYSTIMESTAMP NOT NULL,
    snapshot_date       DATE          NOT NULL,
    sku_id              VARCHAR2(15)  NOT NULL,
    warehouse_id        VARCHAR2(10)  NOT NULL,
    alert_severity      VARCHAR2(25)  NOT NULL,
    raw_qty_on_hand     NUMBER(10)    NOT NULL,
    qty_on_hand_clean   NUMBER(10)    NOT NULL,
    reorder_point_units NUMBER(10)    NOT NULL,
    shortfall_units     NUMBER(10)    NOT NULL,
    stock_cover_days    NUMBER(10,1),
    alert_message       VARCHAR2(300) NOT NULL,
    CONSTRAINT fk_alert_sku FOREIGN KEY (sku_id) REFERENCES dim_product (sku_id),
    CONSTRAINT fk_alert_wh FOREIGN KEY (warehouse_id) REFERENCES dim_warehouse (warehouse_id)
);

CREATE INDEX idx_alert_snap_sev ON stock_alert_log (snapshot_date, alert_severity);
