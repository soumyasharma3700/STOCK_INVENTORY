import math
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")
DOCS_DIR = os.path.join(BASE_DIR, "docs")
os.makedirs(DOCS_DIR, exist_ok=True)

Z = 1.65


def main():
    fact = pd.read_csv(os.path.join(PROC_DIR, "fact_inventory_rop.csv"))
    prod = pd.read_csv(os.path.join(PROC_DIR, "dim_product.csv"))
    df = fact.merge(prod[["sku_id", "sku_name", "category"]], on="sku_id", how="left")

    # Pick 10 diverse items: Stock-Out, Reorder Needed, Healthy, Dead Stock, Negative Stock
    picks = []
    for status in ["Stock-Out", "Reorder Needed", "Healthy", "Dead Stock"]:
        sub = df[df["stock_status"] == status]
        n = 3 if status in ("Stock-Out", "Reorder Needed", "Healthy") else 1
        picks.append(sub.head(n))
    sample = pd.concat(picks, ignore_index=True).head(10)

    # Ensure at least one negative stock row is included
    if (sample["neg_stock_flag"] == 1).sum() == 0:
        neg_row = df[df["neg_stock_flag"] == 1].head(1)
        sample = pd.concat([sample.iloc[:9], neg_row], ignore_index=True)

    rows = []
    for _, r in sample.iterrows():
        d_bar = float(r["avg_daily_demand"])
        s_d = float(r["demand_std_dev"])
        l_bar = float(r["avg_lead_time_days"])
        s_l = float(r["lead_time_std_days"])

        # Manual formula check
        hand_ss_exact = round(Z * math.sqrt(l_bar * (s_d ** 2) + (d_bar ** 2) * (s_l ** 2)), 2)
        hand_rop_exact = round(d_bar * l_bar + hand_ss_exact, 2)
        hand_rop_units = math.ceil(hand_rop_exact)
        hand_cover = round(float(r["qty_on_hand_clean"]) / d_bar, 1) if d_bar > 0 else None

        assert abs(hand_rop_units - int(r["reorder_point_units"])) == 0, (
            f"Mismatch on {r['sku_id']} {r['warehouse_id']}: hand={hand_rop_units} vs pipeline={r['reorder_point_units']}"
        )
        if hand_cover is not None:
            assert abs(hand_cover - float(r["stock_cover_days"])) < 0.05

        rows.append({
            "sku_id": r["sku_id"],
            "warehouse_id": r["warehouse_id"],
            "sku_name": r["sku_name"],
            "qty_on_hand_raw": int(r["raw_qty_on_hand"]),
            "avg_daily_demand": d_bar,
            "demand_std_dev": s_d,
            "avg_lead_time_days": l_bar,
            "lead_time_std_days": s_l,
            "hand_safety_stock_exact": hand_ss_exact,
            "hand_rop_exact": hand_rop_exact,
            "hand_rop_units": hand_rop_units,
            "pipeline_rop_units": int(r["reorder_point_units"]),
            "hand_stock_cover_days": hand_cover if hand_cover is not None else "N/A (0 sales)",
            "stock_status": r["stock_status"],
            "match": "EXACT MATCH",
        })

    out_df = pd.DataFrame(rows)
    out_path = os.path.join(DOCS_DIR, "hand_check_10_items.csv")
    out_df.to_csv(out_path, index=False)
    print("All 10 sample items matched pipeline ROP and stock cover calculations:")
    print(out_df[["sku_id", "warehouse_id", "qty_on_hand_raw", "hand_rop_units", "pipeline_rop_units", "stock_status", "match"]].to_string(index=False))


if __name__ == "__main__":
    main()
