// ============================================================================
// Power Query M Scripts — Inventory & Stock-Out Analysis
// Parameter: pDataFolder (set to your local data\processed\ directory)
// ============================================================================

// Parameter: pDataFolder
"C:\Users\soumy\.gemini\antigravity\scratch\inventory-stockout-analysis\data\processed\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// Query: dim_date
let
    Source = Csv.Document(File.Contents(pDataFolder & "dim_date.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"date_key", type date},
        {"year", Int64.Type},
        {"quarter", type text},
        {"month_num", Int64.Type},
        {"month_name", type text},
        {"week_num", Int64.Type},
        {"day_of_week", type text},
        {"is_weekend", Int64.Type}
    })
in
    Typed

// Query: dim_warehouse
let
    Source = Csv.Document(File.Contents(pDataFolder & "dim_warehouse.csv"), [Delimiter=",", Columns=3, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"warehouse_id", type text},
        {"warehouse_name", type text},
        {"region", type text}
    })
in
    Typed

// Query: dim_supplier
let
    Source = Csv.Document(File.Contents(pDataFolder & "dim_supplier.csv"), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"supplier_id", type text},
        {"supplier_name", type text},
        {"nominal_lead_time_days", type number},
        {"expected_lt_std_days", type number},
        {"contract_otif_target", type number},
        {"payment_terms", type text}
    })
in
    Typed

// Query: dim_product
let
    Source = Csv.Document(File.Contents(pDataFolder & "dim_product.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"sku_id", type text},
        {"sku_name", type text},
        {"category", type text},
        {"supplier_id", type text},
        {"unit_cost_inr", type number},
        {"uom", type text},
        {"abc_class", type text},
        {"active_flag", type text}
    })
in
    Typed

// Query: fact_inventory_rop
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_inventory_rop.csv"), [Delimiter=",", Columns=33, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"snapshot_date", type date},
        {"sku_id", type text},
        {"warehouse_id", type text},
        {"qty_on_hand", Int64.Type},
        {"qty_reserved", Int64.Type},
        {"qty_on_order", Int64.Type},
        {"raw_qty_on_hand", Int64.Type},
        {"neg_stock_flag", Int64.Type},
        {"qty_on_hand_clean", Int64.Type},
        {"supplier_id", type text},
        {"unit_cost_inr", type number},
        {"abc_class", type text},
        {"nominal_lead_time_days", type number},
        {"expected_lt_std_days", type number},
        {"total_units_sold_180d", type number},
        {"active_sale_days", Int64.Type},
        {"avg_daily_demand", type number},
        {"demand_std_dev", type number},
        {"po_count", Int64.Type},
        {"avg_lead_time_days", type number},
        {"lead_time_std_days", type number},
        {"max_lead_time_days", Int64.Type},
        {"safety_stock_exact", type number},
        {"safety_stock_units", Int64.Type},
        {"rop_exact", type number},
        {"reorder_point_units", Int64.Type},
        {"zero_sales_flag", Int64.Type},
        {"stockout_flag", Int64.Type},
        {"stock_cover_days", type number},
        {"reorder_alert_flag", Int64.Type},
        {"inventory_value_inr", type number},
        {"shortfall_units", Int64.Type},
        {"stock_status", type text}
    })
in
    Typed

// Query: fact_sales_daily
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_sales_daily.csv"), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"txn_id", type text},
        {"txn_date", type date},
        {"sku_id", type text},
        {"warehouse_id", type text},
        {"qty_sold", type number},
        {"unit_price_inr", type number}
    })
in
    Typed

// Query: fact_po_receipts
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_po_receipts.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"po_number", type text},
        {"sku_id", type text},
        {"supplier_id", type text},
        {"warehouse_id", type text},
        {"order_date", type date},
        {"receipt_date", type date},
        {"qty_ordered", Int64.Type},
        {"qty_received", Int64.Type},
        {"actual_lead_time_days", Int64.Type}
    })
in
    Typed
