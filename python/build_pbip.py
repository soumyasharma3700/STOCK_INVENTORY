import json
import os
import uuid

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")
PBI_DIR = os.path.join(BASE_DIR, "powerbi")
SM_DIR = os.path.join(PBI_DIR, "InventoryStockOut.SemanticModel")
SM_DEF_DIR = os.path.join(SM_DIR, "definition")
SM_TBL_DIR = os.path.join(SM_DEF_DIR, "tables")
RPT_DIR = os.path.join(PBI_DIR, "InventoryStockOut.Report")

for d in [SM_TBL_DIR, RPT_DIR]:
    os.makedirs(d, exist_ok=True)


def uid():
    return str(uuid.uuid4())


def write_text(path, content):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def build_pbip_root():
    pbip = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": "InventoryStockOut.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    write_text(os.path.join(PBI_DIR, "InventoryStockOut.pbip"), json.dumps(pbip, indent=2))


def build_semantic_model_meta():
    write_text(
        os.path.join(SM_DIR, ".platform"),
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "SemanticModel", "displayName": "InventoryStockOut"},
            "config": {"version": "2.0", "logicalId": uid()},
        }, indent=2),
    )
    write_text(
        os.path.join(SM_DIR, "definition.pbism"),
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {},
        }, indent=2),
    )
    write_text(os.path.join(SM_DEF_DIR, "database.tmdl"), "database\n\tcompatibilityLevel: 1567\n")
    write_text(
        os.path.join(SM_DEF_DIR, "model.tmdl"),
        "\n".join([
            "model Model",
            "\tculture: en-US",
            "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
            "\tsourceQueryCulture: en-US",
            "\tdataAccessOptions",
            "\t\tlegacyRedirects",
            "\t\treturnErrorValuesAsNull",
            "",
            "ref table dim_product",
            "ref table dim_supplier",
            "ref table dim_warehouse",
            "ref table dim_date",
            "ref table fact_inventory_rop",
            "ref table fact_sales_daily",
            "ref table fact_po_receipts",
            "ref table _Measures",
            "",
        ]),
    )
    proc_path_escaped = PROC_DIR.replace("\\", "\\\\")
    write_text(
        os.path.join(SM_DEF_DIR, "expressions.tmdl"),
        "\n".join([
            f'expression DataFolder = "{proc_path_escaped}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
            f"\tlineageTag: {uid()}",
            "",
        ]),
    )


def csv_partition(table_name: str, columns_spec: list[tuple[str, str]]) -> str:
    type_pairs = ", ".join([f'{{"{c}", {t}}}' for c, t in columns_spec])
    return "\n".join([
        f"\tpartition {table_name} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tlet",
        f'\t\t\t\tSource = Csv.Document(File.Contents(DataFolder & "\\{table_name}.csv"), [Delimiter=",", Columns={len(columns_spec)}, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
        "\t\t\t\tPromoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
        f"\t\t\t\tTyped = Table.TransformColumnTypes(Promoted, {{{type_pairs}}})",
        "\t\t\tin",
        "\t\t\t\tTyped",
    ])


def make_table_tmdl(table_name: str, cols: list[tuple[str, str, str, str]]):
    lines = [f"table {table_name}", f"\tlineageTag: {uid()}", ""]
    for cname, ttype, _, sby in cols:
        lines.extend([
            f"\tcolumn {cname}",
            f"\t\tdataType: {ttype}",
            f"\t\tlineageTag: {uid()}",
            f"\t\tsummarizeBy: {sby}",
            f"\t\tsourceColumn: {cname}",
            "",
        ])
    lines.append(csv_partition(table_name, [(c, m) for c, _, m, _ in cols]))
    lines.append("")
    write_text(os.path.join(SM_TBL_DIR, f"{table_name}.tmdl"), "\n".join(lines))


def build_tables():
    make_table_tmdl("dim_supplier", [
        ("supplier_id", "string", "type text", "none"),
        ("supplier_name", "string", "type text", "none"),
        ("nominal_lead_time_days", "int64", "Int64.Type", "none"),
        ("expected_lt_std_days", "double", "type number", "none"),
        ("contract_otif_target", "double", "type number", "none"),
        ("payment_terms", "string", "type text", "none"),
    ])
    make_table_tmdl("dim_warehouse", [
        ("warehouse_id", "string", "type text", "none"),
        ("warehouse_name", "string", "type text", "none"),
        ("region", "string", "type text", "none"),
    ])
    make_table_tmdl("dim_product", [
        ("sku_id", "string", "type text", "none"),
        ("sku_name", "string", "type text", "none"),
        ("category", "string", "type text", "none"),
        ("supplier_id", "string", "type text", "none"),
        ("unit_cost_inr", "double", "type number", "none"),
        ("uom", "string", "type text", "none"),
        ("abc_class", "string", "type text", "none"),
        ("active_flag", "string", "type text", "none"),
    ])
    make_table_tmdl("dim_date", [
        ("date_key", "dateTime", "type date", "none"),
        ("year", "int64", "Int64.Type", "none"),
        ("quarter", "string", "type text", "none"),
        ("month_num", "int64", "Int64.Type", "none"),
        ("month_name", "string", "type text", "none"),
        ("week_num", "int64", "Int64.Type", "none"),
        ("day_of_week", "string", "type text", "none"),
        ("is_weekend", "int64", "Int64.Type", "none"),
    ])
    make_table_tmdl("fact_inventory_rop", [
        ("snapshot_date", "dateTime", "type date", "none"),
        ("sku_id", "string", "type text", "none"),
        ("warehouse_id", "string", "type text", "none"),
        ("qty_on_hand", "int64", "Int64.Type", "sum"),
        ("qty_reserved", "int64", "Int64.Type", "sum"),
        ("qty_on_order", "int64", "Int64.Type", "sum"),
        ("raw_qty_on_hand", "int64", "Int64.Type", "sum"),
        ("neg_stock_flag", "int64", "Int64.Type", "sum"),
        ("qty_on_hand_clean", "int64", "Int64.Type", "sum"),
        ("supplier_id", "string", "type text", "none"),
        ("unit_cost_inr", "double", "type number", "none"),
        ("abc_class", "string", "type text", "none"),
        ("nominal_lead_time_days", "int64", "Int64.Type", "none"),
        ("expected_lt_std_days", "double", "type number", "none"),
        ("total_units_sold_180d", "int64", "Int64.Type", "sum"),
        ("active_sale_days", "int64", "Int64.Type", "sum"),
        ("avg_daily_demand", "double", "type number", "average"),
        ("demand_std_dev", "double", "type number", "average"),
        ("po_count", "int64", "Int64.Type", "sum"),
        ("avg_lead_time_days", "double", "type number", "average"),
        ("lead_time_std_days", "double", "type number", "average"),
        ("max_lead_time_days", "int64", "Int64.Type", "max"),
        ("safety_stock_exact", "double", "type number", "none"),
        ("safety_stock_units", "int64", "Int64.Type", "sum"),
        ("rop_exact", "double", "type number", "none"),
        ("reorder_point_units", "int64", "Int64.Type", "sum"),
        ("zero_sales_flag", "int64", "Int64.Type", "sum"),
        ("stockout_flag", "int64", "Int64.Type", "sum"),
        ("stock_cover_days", "double", "type number", "average"),
        ("reorder_alert_flag", "int64", "Int64.Type", "sum"),
        ("inventory_value_inr", "double", "type number", "sum"),
        ("shortfall_units", "int64", "Int64.Type", "sum"),
        ("stock_status", "string", "type text", "none"),
    ])
    make_table_tmdl("fact_sales_daily", [
        ("txn_id", "string", "type text", "none"),
        ("txn_date", "dateTime", "type date", "none"),
        ("sku_id", "string", "type text", "none"),
        ("warehouse_id", "string", "type text", "none"),
        ("qty_sold", "int64", "Int64.Type", "sum"),
        ("unit_price_inr", "double", "type number", "none"),
    ])
    make_table_tmdl("fact_po_receipts", [
        ("po_number", "string", "type text", "none"),
        ("sku_id", "string", "type text", "none"),
        ("supplier_id", "string", "type text", "none"),
        ("warehouse_id", "string", "type text", "none"),
        ("order_date", "dateTime", "type date", "none"),
        ("receipt_date", "dateTime", "type date", "none"),
        ("qty_ordered", "int64", "Int64.Type", "sum"),
        ("qty_received", "int64", "Int64.Type", "sum"),
        ("actual_lead_time_days", "int64", "Int64.Type", "average"),
    ])


def build_measures_table():
    measures = [
        ("Total Inventory Value", "SUM(fact_inventory_rop[inventory_value_inr])", "₹#,##0"),
        ("SKU-Warehouse Positions", "COUNTROWS(fact_inventory_rop)", "#,##0"),
        ("Stock-Out Count", "CALCULATE(COUNTROWS(fact_inventory_rop), fact_inventory_rop[stockout_flag] = 1)", "#,##0"),
        ("Stock-Out Rate %", "DIVIDE([Stock-Out Count], [SKU-Warehouse Positions], 0)", "0.0%"),
        ("Reorder Alerts", "CALCULATE(COUNTROWS(fact_inventory_rop), fact_inventory_rop[reorder_alert_flag] = 1)", "#,##0"),
        ("Negative Stock Flags", "CALCULATE(COUNTROWS(fact_inventory_rop), fact_inventory_rop[neg_stock_flag] = 1)", "#,##0"),
        ("Avg Stock Cover Days", "CALCULATE(AVERAGE(fact_inventory_rop[stock_cover_days]), fact_inventory_rop[zero_sales_flag] = 0)", "0.0"),
        ("Dead Stock Value", 'CALCULATE(SUM(fact_inventory_rop[inventory_value_inr]), fact_inventory_rop[stock_status] = "Dead Stock")', "₹#,##0"),
        ("Replenishment Cost", "SUMX(fact_inventory_rop, fact_inventory_rop[shortfall_units] * RELATED(dim_product[unit_cost_inr]))", "₹#,##0"),
        ("Total Units Sold 180D", "SUM(fact_sales_daily[qty_sold])", "#,##0"),
        ("Avg Actual Lead Time", "AVERAGE(fact_po_receipts[actual_lead_time_days])", "0.0"),
        ("On-Time PO %", "DIVIDE(CALCULATE(COUNTROWS(fact_po_receipts), FILTER(fact_po_receipts, fact_po_receipts[actual_lead_time_days] <= RELATED(dim_supplier[nominal_lead_time_days]))), COUNTROWS(fact_po_receipts), 0)", "0.0%"),
    ]
    lines = ["table _Measures", f"\tlineageTag: {uid()}", ""]
    for name, expr, fmt in measures:
        lines.extend([
            f"\tmeasure '{name}' = {expr}",
            f"\t\tformatString: {fmt}",
            f"\t\tlineageTag: {uid()}",
            "",
        ])
    lines.extend([
        "\tpartition _Measures = calculated",
        "\t\tmode: import",
        '\t\tsource = ROW("Placeholder", 1)',
        "",
        "\tcolumn Placeholder",
        "\t\tdataType: int64",
        "\t\tisHidden",
        f"\t\tlineageTag: {uid()}",
        "\t\tsourceColumn: [Placeholder]",
        "",
    ])
    write_text(os.path.join(SM_TBL_DIR, "_Measures.tmdl"), "\n".join(lines))


def build_relationships():
    rels = [
        ("fact_inventory_rop", "sku_id", "dim_product", "sku_id", "true"),
        ("fact_inventory_rop", "warehouse_id", "dim_warehouse", "warehouse_id", "true"),
        ("dim_product", "supplier_id", "dim_supplier", "supplier_id", "true"),
        ("fact_sales_daily", "sku_id", "dim_product", "sku_id", "true"),
        ("fact_sales_daily", "warehouse_id", "dim_warehouse", "warehouse_id", "true"),
        ("fact_sales_daily", "txn_date", "dim_date", "date_key", "true"),
        ("fact_po_receipts", "sku_id", "dim_product", "sku_id", "true"),
        ("fact_po_receipts", "warehouse_id", "dim_warehouse", "warehouse_id", "true"),
        ("fact_po_receipts", "supplier_id", "dim_supplier", "supplier_id", "false"),
    ]
    lines = []
    for f_tbl, f_col, t_tbl, t_col, active in rels:
        lines.extend([
            f"relationship {uid()}",
            f"\tfromColumn: {f_tbl}.{f_col}",
            f"\ttoColumn: {t_tbl}.{t_col}",
            f"\tisActive: {active}",
            "",
        ])
    write_text(os.path.join(SM_DEF_DIR, "relationships.tmdl"), "\n".join(lines))


def make_visual(x, y, w, h, config_obj, z=1):
    return {
        "x": x,
        "y": y,
        "z": z,
        "width": w,
        "height": h,
        "config": json.dumps(config_obj),
        "filters": "[]",
    }


def kpi_card_cfg(name, measure_name, title_text):
    return {
        "name": name,
        "singleVisual": {
            "visualType": "card",
            "projections": {"Values": [{"queryRef": f"_Measures.{measure_name}"}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "m", "Entity": "_Measures", "Type": 0}],
                "Select": [{"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": f"_Measures.{measure_name}"}],
            },
            "vcObjects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title_text}'"}}}}}]
            },
        },
    }


def slicer_cfg(name, table, col, title_text):
    return {
        "name": name,
        "singleVisual": {
            "visualType": "slicer",
            "projections": {"Values": [{"queryRef": f"{table}.{col}", "active": True}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "t", "Entity": table, "Type": 0}],
                "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}, "Name": f"{table}.{col}"}],
            },
            "objects": {"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}]},
            "vcObjects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title_text}'"}}}}}]
            },
        },
    }


def bar_cfg(name, cat_table, cat_cols, val_measure, title_text, vtype="clusteredBarChart"):
    cats = [{"queryRef": f"{cat_table}.{c}", "active": True} for c in cat_cols]
    selects = [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": c}, "Name": f"{cat_table}.{c}"} for c in cat_cols]
    selects.append({"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": val_measure}, "Name": f"_Measures.{val_measure}"})
    return {
        "name": name,
        "singleVisual": {
            "visualType": vtype,
            "projections": {"Category": cats, "Y": [{"queryRef": f"_Measures.{val_measure}"}]},
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "c", "Entity": cat_table, "Type": 0}, {"Name": "m", "Entity": "_Measures", "Type": 0}],
                "Select": selects,
            },
            "vcObjects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title_text}'"}}}}}]
            },
        },
    }


def table_cfg(name, cols_list, title_text):
    projections = [{"queryRef": f"{t}.{c}"} for t, c, _ in cols_list]
    from_entities = []
    seen = {}
    for t, _, _ in cols_list:
        if t not in seen:
            alias = f"t{len(seen)}"
            seen[t] = alias
            from_entities.append({"Name": alias, "Entity": t, "Type": 0})
    selects = []
    for t, c, is_m in cols_list:
        al = seen[t]
        if is_m:
            selects.append({"Measure": {"Expression": {"SourceRef": {"Source": al}}, "Property": c}, "Name": f"{t}.{c}"})
        else:
            selects.append({"Column": {"Expression": {"SourceRef": {"Source": al}}, "Property": c}, "Name": f"{t}.{c}"})
    return {
        "name": name,
        "singleVisual": {
            "visualType": "tableEx",
            "projections": {"Values": projections},
            "prototypeQuery": {"Version": 2, "From": from_entities, "Select": selects},
            "vcObjects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title_text}'"}}}}}]
            },
        },
    }


def build_report():
    write_text(
        os.path.join(RPT_DIR, ".platform"),
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "Report", "displayName": "InventoryStockOut"},
            "config": {"version": "2.0", "logicalId": uid()},
        }, indent=2),
    )
    write_text(
        os.path.join(RPT_DIR, "definition.pbir"),
        json.dumps({
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": "../InventoryStockOut.SemanticModel"}},
        }, indent=2),
    )

    page1_visuals = [
        make_visual(20, 15, 200, 70, slicer_cfg("slicer_wh", "dim_warehouse", "warehouse_name", "Warehouse")),
        make_visual(230, 15, 200, 70, slicer_cfg("slicer_cat", "dim_product", "category", "Category")),
        make_visual(440, 15, 160, 70, slicer_cfg("slicer_abc", "dim_product", "abc_class", "ABC Class")),
        make_visual(610, 15, 200, 70, slicer_cfg("slicer_status", "fact_inventory_rop", "stock_status", "Stock Status")),
        make_visual(20, 100, 195, 100, kpi_card_cfg("kpi_val", "Total Inventory Value", "Inventory Value")),
        make_visual(225, 100, 195, 100, kpi_card_cfg("kpi_so", "Stock-Out Count", "Stock-Out Positions")),
        make_visual(430, 100, 195, 100, kpi_card_cfg("kpi_sor", "Stock-Out Rate %", "Stock-Out Rate")),
        make_visual(635, 100, 195, 100, kpi_card_cfg("kpi_rop", "Reorder Alerts", "Reorder Alerts")),
        make_visual(840, 100, 195, 100, kpi_card_cfg("kpi_cov", "Avg Stock Cover Days", "Avg Cover (Days)")),
        make_visual(1045, 100, 210, 100, kpi_card_cfg("kpi_dead", "Dead Stock Value", "Dead Stock Value")),
        make_visual(20, 215, 580, 240, bar_cfg("bar_status", "fact_inventory_rop", ["stock_status"], "SKU-Warehouse Positions", "Positions by Stock Status")),
        make_visual(615, 215, 640, 240, bar_cfg("col_cat_drill", "dim_product", ["category", "sku_name"], "Stock-Out Count", "Stock-Outs by Category (Drill to SKU)", "clusteredColumnChart")),
        make_visual(20, 470, 1235, 235, table_cfg("tbl_alerts", [
            ("fact_inventory_rop", "warehouse_id", False),
            ("dim_product", "sku_id", False),
            ("dim_product", "sku_name", False),
            ("dim_product", "abc_class", False),
            ("fact_inventory_rop", "raw_qty_on_hand", False),
            ("fact_inventory_rop", "reorder_point_units", False),
            ("fact_inventory_rop", "stock_cover_days", False),
            ("fact_inventory_rop", "shortfall_units", False),
            ("fact_inventory_rop", "stock_status", False),
        ], "Actionable Stock-Out & Reorder Table")),
    ]

    page2_visuals = [
        make_visual(20, 15, 220, 70, slicer_cfg("p2_slicer_wh", "dim_warehouse", "warehouse_name", "Warehouse")),
        make_visual(250, 15, 220, 70, slicer_cfg("p2_slicer_cat", "dim_product", "category", "Category")),
        make_visual(20, 100, 600, 260, bar_cfg("p2_bar_cov", "dim_product", ["category"], "Avg Stock Cover Days", "Avg Stock Cover Days by Category")),
        make_visual(640, 100, 615, 260, bar_cfg("p2_col_rep", "dim_warehouse", ["warehouse_name"], "Replenishment Cost", "Replenishment Cost by Warehouse", "clusteredColumnChart")),
        make_visual(20, 375, 1235, 330, table_cfg("p2_tbl_rop", [
            ("dim_product", "sku_id", False),
            ("dim_product", "sku_name", False),
            ("dim_warehouse", "warehouse_name", False),
            ("fact_inventory_rop", "avg_daily_demand", False),
            ("fact_inventory_rop", "avg_lead_time_days", False),
            ("fact_inventory_rop", "safety_stock_units", False),
            ("fact_inventory_rop", "reorder_point_units", False),
            ("fact_inventory_rop", "qty_on_hand_clean", False),
            ("fact_inventory_rop", "stock_cover_days", False),
            ("fact_inventory_rop", "stock_status", False),
        ], "Reorder Point & Stock Cover Detail")),
    ]

    page3_visuals = [
        make_visual(20, 15, 260, 100, kpi_card_cfg("p3_kpi_lt", "Avg Actual Lead Time", "Avg Actual Lead Time (Days)")),
        make_visual(295, 15, 260, 100, kpi_card_cfg("p3_kpi_ot", "On-Time PO %", "Supplier On-Time %")),
        make_visual(570, 15, 260, 100, kpi_card_cfg("p3_kpi_sold", "Total Units Sold 180D", "180-Day Units Sold")),
        make_visual(20, 130, 610, 270, bar_cfg("p3_bar_sup_lt", "dim_supplier", ["supplier_name"], "Avg Actual Lead Time", "Avg Actual Lead Time by Supplier")),
        make_visual(645, 130, 610, 270, bar_cfg("p3_bar_sup_ot", "dim_supplier", ["supplier_name"], "On-Time PO %", "On-Time Delivery % by Supplier")),
        make_visual(20, 415, 1235, 290, bar_cfg("p3_line_sales", "dim_date", ["month_name", "date_key"], "Total Units Sold 180D", "Daily & Monthly Demand Trend (Drill-Down)", "lineChart")),
    ]

    report_json = {
        "config": json.dumps({"version": "5.53", "themeCollection": {"baseTheme": {"name": "CY24SU06", "version": "5.53", "type": 2}}}),
        "layoutOptimization": 0,
        "resourcePackages": [],
        "sections": [
            {"name": "ReportSection1", "displayName": "Executive Overview", "visualContainers": page1_visuals, "config": "{}", "displayOption": 1, "width": 1280, "height": 720, "ordinal": 0},
            {"name": "ReportSection2", "displayName": "Reorder Point & Cover", "visualContainers": page2_visuals, "config": "{}", "displayOption": 1, "width": 1280, "height": 720, "ordinal": 1},
            {"name": "ReportSection3", "displayName": "Supplier Lead Time & Demand", "visualContainers": page3_visuals, "config": "{}", "displayOption": 1, "width": 1280, "height": 720, "ordinal": 2},
        ],
    }
    write_text(os.path.join(RPT_DIR, "report.json"), json.dumps(report_json, indent=2))


def main():
    build_pbip_root()
    build_semantic_model_meta()
    build_tables()
    build_measures_table()
    build_relationships()
    build_report()
    print("Power BI project (.pbip) created at:", os.path.join(PBI_DIR, "InventoryStockOut.pbip"))


if __name__ == "__main__":
    main()
