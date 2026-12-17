import json
import math
import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(PROC_DIR, exist_ok=True)

AS_OF_DATE = pd.Timestamp("2026-12-15")
WINDOW_DAYS = 180
START_DATE = AS_OF_DATE - pd.Timedelta(days=WINDOW_DAYS - 1)
Z_SCORE = 1.65  # 95% cycle service level


def clean_products(df: pd.DataFrame, dq: dict) -> pd.DataFrame:
    df = df.copy()
    raw_cats = df["category"].copy()
    df["category"] = (
        df["category"]
        .astype(str)
        .str.strip()
        .str.title()
        .str.replace("&", "&", regex=False)
    )
    # Fix title-casing on 'Pvc' if any, keep clean labels
    df["category"] = df["category"].replace({
        "Cables & Wiring": "Cables & Wiring",
        "Pneumatics & Valves": "Pneumatics & Valves",
        "Tools & Abrasives": "Tools & Abrasives",
        "Piping & Plumbing": "Piping & Plumbing",
    })
    dq["products_category_normalized"] = int((raw_cats != df["category"]).sum())

    missing_cost = int(df["unit_cost_inr"].isna().sum())
    dq["products_missing_unit_cost_imputed"] = missing_cost
    if missing_cost > 0:
        cat_medians = df.groupby("category")["unit_cost_inr"].transform("median")
        df["unit_cost_inr"] = df["unit_cost_inr"].fillna(cat_medians).round(2)

    return df


def clean_sales(df: pd.DataFrame, dq: dict) -> pd.DataFrame:
    df = df.copy()
    dq["sales_raw_rows"] = int(len(df))
    parsed = pd.to_datetime(df["txn_date"], errors="coerce")
    bad_parse = int(parsed.isna().sum())
    future_rows = int((parsed > AS_OF_DATE).sum())

    df["txn_date_dt"] = parsed
    df = df[df["txn_date_dt"].notna() & (df["txn_date_dt"] <= AS_OF_DATE)].copy()
    df["txn_date"] = df["txn_date_dt"].dt.strftime("%Y-%m-%d")
    df = df.drop(columns=["txn_date_dt"])

    dq["sales_invalid_date_dropped"] = bad_parse
    dq["sales_future_date_dropped"] = future_rows
    dq["sales_clean_rows"] = int(len(df))
    return df


def clean_inventory(df: pd.DataFrame, dq: dict) -> pd.DataFrame:
    df = df.copy()
    dq["inventory_raw_rows"] = int(len(df))
    df = df.drop_duplicates(subset=["snapshot_date", "sku_id", "warehouse_id"], keep="first").copy()
    dq["inventory_duplicates_removed"] = dq["inventory_raw_rows"] - int(len(df))

    df["raw_qty_on_hand"] = df["qty_on_hand"].astype(int)
    df["neg_stock_flag"] = (df["raw_qty_on_hand"] < 0).astype(int)
    dq["inventory_negative_stock_rows"] = int(df["neg_stock_flag"].sum())

    # Clamp negative on-hand to 0 for operational stock-cover and stock-out math
    df["qty_on_hand_clean"] = df["raw_qty_on_hand"].clip(lower=0)
    return df


def compute_demand_stats(inv_df: pd.DataFrame, sales_df: pd.DataFrame) -> pd.DataFrame:
    # Build complete 180-day calendar per stocked (sku_id, warehouse_id) so zero-sale days count
    daily_agg = (
        sales_df.groupby(["sku_id", "warehouse_id", "txn_date"], as_index=False)["qty_sold"]
        .sum()
    )
    all_dates = pd.date_range(START_DATE, AS_OF_DATE, freq="D").strftime("%Y-%m-%d")
    pairs = inv_df[["sku_id", "warehouse_id"]].drop_duplicates()

    grid = pairs.merge(pd.DataFrame({"txn_date": all_dates}), how="cross")
    grid = grid.merge(daily_agg, on=["sku_id", "warehouse_id", "txn_date"], how="left")
    grid["qty_sold"] = grid["qty_sold"].fillna(0.0)

    stats = (
        grid.groupby(["sku_id", "warehouse_id"], as_index=False)
        .agg(
            total_units_sold_180d=("qty_sold", "sum"),
            active_sale_days=("qty_sold", lambda s: int((s > 0).sum())),
            avg_daily_demand=("qty_sold", "mean"),
            demand_std_dev=("qty_sold", lambda s: float(s.std(ddof=1))),
        )
    )
    stats["avg_daily_demand"] = stats["avg_daily_demand"].round(4)
    stats["demand_std_dev"] = stats["demand_std_dev"].round(4)
    return stats


def compute_lead_time_stats(po_df: pd.DataFrame, products_df: pd.DataFrame, suppliers_df: pd.DataFrame) -> pd.DataFrame:
    sku_sup = products_df[["sku_id", "supplier_id"]]
    po_stats = (
        po_df.groupby(["sku_id", "warehouse_id"], as_index=False)
        .agg(
            po_count=("po_number", "count"),
            avg_lead_time_days=("actual_lead_time_days", "mean"),
            lead_time_std_days=("actual_lead_time_days", lambda s: float(s.std(ddof=1)) if len(s) > 1 else 0.0),
            max_lead_time_days=("actual_lead_time_days", "max"),
        )
    )
    po_stats["avg_lead_time_days"] = po_stats["avg_lead_time_days"].round(4)
    po_stats["lead_time_std_days"] = po_stats["lead_time_std_days"].round(4)
    return po_stats


def classify_and_calculate_rop(inv_df, demand_df, lt_df, products_df, suppliers_df) -> pd.DataFrame:
    merged = (
        inv_df
        .merge(products_df[["sku_id", "supplier_id", "unit_cost_inr", "abc_class"]], on="sku_id", how="left")
        .merge(suppliers_df[["supplier_id", "nominal_lead_time_days", "expected_lt_std_days"]], on="supplier_id", how="left")
        .merge(demand_df, on=["sku_id", "warehouse_id"], how="left")
        .merge(lt_df, on=["sku_id", "warehouse_id"], how="left")
    )

    merged["avg_lead_time_days"] = merged["avg_lead_time_days"].fillna(merged["nominal_lead_time_days"])
    merged["lead_time_std_days"] = merged["lead_time_std_days"].fillna(merged["expected_lt_std_days"])
    merged["avg_daily_demand"] = merged["avg_daily_demand"].fillna(0.0)
    merged["demand_std_dev"] = merged["demand_std_dev"].fillna(0.0)

    # Safety stock with both demand and lead-time variability:
    # SS = Z * sqrt(L_bar * sigma_D^2 + D_bar^2 * sigma_L^2)
    variance_term = (
        merged["avg_lead_time_days"] * (merged["demand_std_dev"] ** 2)
        + (merged["avg_daily_demand"] ** 2) * (merged["lead_time_std_days"] ** 2)
    )
    merged["safety_stock_exact"] = (Z_SCORE * np.sqrt(variance_term)).round(2)
    merged["safety_stock_units"] = np.ceil(merged["safety_stock_exact"]).astype(int)

    merged["rop_exact"] = (
        merged["avg_daily_demand"] * merged["avg_lead_time_days"] + merged["safety_stock_exact"]
    ).round(2)
    merged["reorder_point_units"] = np.ceil(merged["rop_exact"]).astype(int)

    merged["zero_sales_flag"] = (merged["total_units_sold_180d"] == 0).astype(int)
    merged["stockout_flag"] = (merged["qty_on_hand_clean"] == 0).astype(int)

    merged["stock_cover_days"] = np.where(
        merged["avg_daily_demand"] > 0,
        (merged["qty_on_hand_clean"] / merged["avg_daily_demand"]).round(1),
        np.nan,
    )

    merged["reorder_alert_flag"] = (
        (merged["zero_sales_flag"] == 0) & (merged["qty_on_hand_clean"] <= merged["reorder_point_units"])
    ).astype(int)

    merged["inventory_value_inr"] = (merged["qty_on_hand_clean"] * merged["unit_cost_inr"]).round(2)
    merged["shortfall_units"] = np.where(
        merged["reorder_alert_flag"] == 1,
        np.maximum(0, merged["reorder_point_units"] - merged["qty_on_hand_clean"]),
        0,
    )

    def get_status(row):
        if row["stockout_flag"] == 1:
            return "Stock-Out"
        if row["zero_sales_flag"] == 1:
            return "Dead Stock"
        if row["qty_on_hand_clean"] <= row["reorder_point_units"]:
            return "Reorder Needed"
        if pd.notna(row["stock_cover_days"]) and row["stock_cover_days"] > 90:
            return "Overstock"
        return "Healthy"

    merged["stock_status"] = merged.apply(get_status, axis=1)
    return merged


def build_dim_date() -> pd.DataFrame:
    dates = pd.date_range(START_DATE, AS_OF_DATE, freq="D")
    return pd.DataFrame({
        "date_key": dates.strftime("%Y-%m-%d"),
        "year": dates.year,
        "quarter": "Q" + dates.quarter.astype(str),
        "month_num": dates.month,
        "month_name": dates.strftime("%b %Y"),
        "week_num": dates.isocalendar().week.astype(int),
        "day_of_week": dates.strftime("%a"),
        "is_weekend": dates.weekday.isin([5, 6]).astype(int),
    })


def main():
    dq = {"as_of_date": AS_OF_DATE.strftime("%Y-%m-%d"), "window_days": WINDOW_DAYS, "service_level_z": Z_SCORE}

    suppliers = pd.read_csv(os.path.join(RAW_DIR, "suppliers_raw.csv"))
    warehouses = pd.read_csv(os.path.join(RAW_DIR, "warehouses_raw.csv"))
    products = clean_products(pd.read_csv(os.path.join(RAW_DIR, "products_raw.csv")), dq)
    sales = clean_sales(pd.read_csv(os.path.join(RAW_DIR, "sales_transactions_raw.csv")), dq)
    inv = clean_inventory(pd.read_csv(os.path.join(RAW_DIR, "inventory_snapshot_raw.csv")), dq)
    po = pd.read_csv(os.path.join(RAW_DIR, "po_receipts_raw.csv"))

    demand_stats = compute_demand_stats(inv, sales)
    lt_stats = compute_lead_time_stats(po, products, suppliers)
    fact_inv = classify_and_calculate_rop(inv, demand_stats, lt_stats, products, suppliers)

    dq["inventory_clean_rows"] = int(len(fact_inv))
    dq["zero_sales_sku_wh_pairs"] = int(fact_inv["zero_sales_flag"].sum())
    dq["stockout_sku_wh_pairs"] = int(fact_inv["stockout_flag"].sum())
    dq["reorder_alert_sku_wh_pairs"] = int(fact_inv["reorder_alert_flag"].sum())
    dq["status_breakdown"] = fact_inv["stock_status"].value_counts().to_dict()

    # Save star-schema processed tables
    products.to_csv(os.path.join(PROC_DIR, "dim_product.csv"), index=False)
    suppliers.to_csv(os.path.join(PROC_DIR, "dim_supplier.csv"), index=False)
    warehouses.to_csv(os.path.join(PROC_DIR, "dim_warehouse.csv"), index=False)
    build_dim_date().to_csv(os.path.join(PROC_DIR, "dim_date.csv"), index=False)
    fact_inv.to_csv(os.path.join(PROC_DIR, "fact_inventory_rop.csv"), index=False)
    sales.to_csv(os.path.join(PROC_DIR, "fact_sales_daily.csv"), index=False)
    po.to_csv(os.path.join(PROC_DIR, "fact_po_receipts.csv"), index=False)

    with open(os.path.join(PROC_DIR, "data_quality_summary.json"), "w", encoding="utf-8") as f:
        json.dump(dq, f, indent=2)

    print("Processed star-schema tables written to", PROC_DIR)
    print("Summary:", json.dumps(dq, indent=2))


if __name__ == "__main__":
    main()
