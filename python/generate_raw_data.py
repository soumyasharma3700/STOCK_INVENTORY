import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)

AS_OF_DATE = datetime(2026, 12, 15)
START_DATE = AS_OF_DATE - timedelta(days=179)

WAREHOUSES = [
    ("WH-BLR", "Bengaluru Central", "South"),
    ("WH-PUN", "Pune Chakan", "West"),
    ("WH-DEL", "Gurugram Hub", "North"),
    ("WH-CHN", "Chennai Sriperumbudur", "South"),
]

SUPPLIERS = [
    ("SUP-101", "SKF Industrial Bearings", 7, 1.8, 0.94),
    ("SUP-102", "Polycab Wires & Cables", 5, 1.2, 0.96),
    ("SUP-103", "Unbrako Fasteners Ltd", 4, 0.9, 0.97),
    ("SUP-104", "Karam Safety Equipment", 6, 1.5, 0.92),
    ("SUP-105", "L&T Switchgear Div", 10, 3.1, 0.88),
    ("SUP-106", "Festo Pneumatics India", 12, 3.8, 0.85),
    ("SUP-107", "Taparia Hand Tools", 5, 1.1, 0.95),
    ("SUP-108", "Audco Valves & Fittings", 9, 2.6, 0.89),
    ("SUP-109", "3M Industrial Abrasives", 6, 1.4, 0.93),
    ("SUP-110", "Schneider Electric Ind", 11, 2.9, 0.90),
    ("SUP-111", "Bosch Power Tools", 8, 2.2, 0.91),
    ("SUP-112", "Supreme PVC & Piping", 4, 1.0, 0.96),
]

CATALOG = {
    "Bearings": [
        ("Deep Groove Ball Bearing 6205-2RS", "SUP-101", 340.0, "EA"),
        ("Tapered Roller Bearing 30206", "SUP-101", 620.0, "EA"),
        ("Pillow Block Unit UCP205", "SUP-101", 890.0, "EA"),
        ("Spherical Roller Bearing 22210", "SUP-101", 2450.0, "EA"),
        ("Needle Roller Bearing HK2020", "SUP-101", 215.0, "EA"),
        ("Angular Contact Bearing 7206B", "SUP-101", 1180.0, "EA"),
        ("Flanged Bearing Unit UCF204", "SUP-101", 760.0, "EA"),
        ("Thrust Ball Bearing 51108", "SUP-101", 410.0, "EA"),
    ],
    "Cables & Wiring": [
        ("FR PVC Copper Cable 2.5 sqmm (90m)", "SUP-102", 2150.0, "COIL"),
        ("Armoured Power Cable 4C x 16 sqmm", "SUP-102", 480.0, "MTR"),
        ("Flexible Control Cable 12C x 1.5 sqmm", "SUP-102", 195.0, "MTR"),
        ("Single Core 1.5 sqmm Red Wire (90m)", "SUP-102", 1380.0, "COIL"),
        ("Cat6 UTP Shielded Cable Box 305m", "SUP-102", 6400.0, "BOX"),
        ("3-Core Submersible Flat Cable 4 sqmm", "SUP-102", 240.0, "MTR"),
        ("Heat Shrinkable Termination Kit 11kV", "SUP-110", 1850.0, "KIT"),
        ("DIN Rail Terminal Block 4 sqmm (50pk)", "SUP-110", 920.0, "PKT"),
    ],
    "Fasteners": [
        ("Hex Socket Head Cap Screw M8x30 (100pk)", "SUP-103", 460.0, "PKT"),
        ("SS304 Hex Bolt M12x50 (50pk)", "SUP-103", 780.0, "PKT"),
        ("Nyloc Lock Nut M10 Grade 8 (100pk)", "SUP-103", 310.0, "PKT"),
        ("Spring Washer M12 Zinc Plated (200pk)", "SUP-103", 190.0, "PKT"),
        ("Anchor Fastener Wedge Type M10x100 (25pk)", "SUP-103", 640.0, "PKT"),
        ("Threaded Rod M16 x 1000mm GI", "SUP-103", 230.0, "EA"),
        ("Pop Rivet Aluminium 4.8x12mm (500pk)", "SUP-103", 420.0, "PKT"),
        ("Grub Screw M6x12 Allen (100pk)", "SUP-103", 175.0, "PKT"),
    ],
    "Safety Gear": [
        ("Industrial Safety Helmet HDPE Yellow", "SUP-104", 265.0, "EA"),
        ("Cut-Resistant Nitrile Gloves Size L", "SUP-104", 145.0, "PAIR"),
        ("Full Body Safety Harness Double Lanyard", "SUP-104", 1950.0, "EA"),
        ("Clear Anti-Fog Safety Goggles", "SUP-104", 185.0, "EA"),
        ("Steel Toe Safety Shoes Size 9", "SUP-104", 1420.0, "PAIR"),
        ("High-Vis Reflective Vest Orange", "SUP-104", 160.0, "EA"),
        ("3M N95 Particulate Respirator (20pk)", "SUP-109", 1120.0, "BOX"),
        ("Ear Muff Noise Reduction 27dB", "SUP-109", 540.0, "EA"),
    ],
    "Switchgear": [
        ("MCB 32A Double Pole C-Curve", "SUP-105", 490.0, "EA"),
        ("MCCB 100A 3-Pole 25kA", "SUP-105", 4250.0, "EA"),
        ("Power Contactor 25A 230V AC Coil", "SUP-105", 1340.0, "EA"),
        ("Thermal Overload Relay 9-14A", "SUP-105", 1180.0, "EA"),
        ("RCCB 40A 4-Pole 30mA", "SUP-110", 2680.0, "EA"),
        ("Digital Panel Voltmeter 0-500V", "SUP-110", 790.0, "EA"),
        ("Push Button Station Start/Stop IP65", "SUP-110", 560.0, "EA"),
        ("SMPS 24V DC 5A DIN Rail", "SUP-110", 2150.0, "EA"),
    ],
    "Pneumatics & Valves": [
        ("Solenoid Valve 5/2 Way 24V DC 1/4 BSP", "SUP-106", 1680.0, "EA"),
        ("FRL Unit Air Filter Regulator 3/8 BSP", "SUP-106", 2450.0, "EA"),
        ("PU Pneumatic Tubing 8mm Blue (100m)", "SUP-106", 1920.0, "COIL"),
        ("Push-In Straight Fitting 8mm x 1/4", "SUP-106", 95.0, "EA"),
        ("SS316 Ball Valve 1 Inch Flanged", "SUP-108", 2850.0, "EA"),
        ("Cast Iron Gate Valve 2 Inch PN16", "SUP-108", 3600.0, "EA"),
        ("Wafer Butterfly Valve 3 Inch EPDM", "SUP-108", 3150.0, "EA"),
        ("Brass Non-Return Valve 3/4 Inch", "SUP-108", 680.0, "EA"),
    ],
    "Tools & Abrasives": [
        ("Combination Spanner Set 8-24mm (12pc)", "SUP-107", 1150.0, "SET"),
        ("Heavy Duty Pipe Wrench 14 Inch", "SUP-107", 740.0, "EA"),
        ("Digital Vernier Caliper 150mm", "SUP-107", 1650.0, "EA"),
        ("Angle Grinder 4 Inch 850W GWS800", "SUP-111", 3290.0, "EA"),
        ("SDS-Plus Hammer Drill 20mm", "SUP-111", 5850.0, "EA"),
        ("Cut-Off Wheel 4 Inch Metal (25pk)", "SUP-109", 625.0, "PKT"),
        ("Flap Disc Zirconia 60 Grit (10pk)", "SUP-109", 490.0, "PKT"),
        ("Masking Tape 48mm x 50m (6pk)", "SUP-109", 360.0, "PKT"),
    ],
    "Piping & Plumbing": [
        ("UPVC Schedule 80 Pipe 1 Inch (3m)", "SUP-112", 420.0, "LEN"),
        ("UPVC Elbow 90 Deg 1 Inch", "SUP-112", 45.0, "EA"),
        ("CPVC Ball Valve 3/4 Inch Socket", "SUP-112", 210.0, "EA"),
        ("Solvent Cement Heavy Duty 250ml", "SUP-112", 185.0, "CAN"),
    ],
}


def build_suppliers():
    rows = []
    for sid, name, lt, lt_sd, otif in SUPPLIERS:
        rows.append({
            "supplier_id": sid,
            "supplier_name": name,
            "nominal_lead_time_days": lt,
            "expected_lt_std_days": lt_sd,
            "contract_otif_target": otif,
            "payment_terms": random.choice(["Net 30", "Net 45", "Net 60"]),
        })
    return pd.DataFrame(rows)


def build_products():
    rows = []
    idx = 1001
    for cat, items in CATALOG.items():
        for name, sup_id, cost, uom in items:
            sku = f"MRO-{idx}"
            idx += 1
            # Introduce realistic messy category casing on ~10% of rows
            raw_cat = cat
            if random.random() < 0.08:
                raw_cat = cat.lower() + " "
            elif random.random() < 0.05:
                raw_cat = cat.upper()

            abc = random.choices(["A", "B", "C"], weights=[0.22, 0.38, 0.40])[0]
            rows.append({
                "sku_id": sku,
                "sku_name": name,
                "category": raw_cat,
                "supplier_id": sup_id,
                "unit_cost_inr": round(cost * random.uniform(0.96, 1.05), 2),
                "uom": uom,
                "abc_class": abc,
                "active_flag": "Y",
            })
    df = pd.DataFrame(rows)
    # Inject 2 missing unit_cost values
    df.loc[df.sample(2, random_state=SEED).index, "unit_cost_inr"] = np.nan
    return df


def build_sales_and_inventory(products_df, suppliers_df):
    sup_lt_map = suppliers_df.set_index("supplier_id")[["nominal_lead_time_days", "expected_lt_std_days"]].to_dict("index")

    # Assign demand profiles per SKU-warehouse
    sku_ids = products_df["sku_id"].tolist()
    # Pick 6 dead-stock SKUs (zero sales across all warehouses)
    dead_skus = set(random.sample(sku_ids, 6))

    sales_rows = []
    inv_rows = []
    po_rows = []

    txn_counter = 500001
    po_counter = 80001

    for _, prod in products_df.iterrows():
        sku = prod["sku_id"]
        sup_id = prod["supplier_id"]
        lt_nom = sup_lt_map[sup_id]["nominal_lead_time_days"]
        lt_sd = sup_lt_map[sup_id]["expected_lt_std_days"]

        for wh_id, wh_name, region in WAREHOUSES:
            # Not every SKU is stocked in every warehouse (~80% coverage)
            if random.random() < 0.18:
                continue

            is_dead = sku in dead_skus or (random.random() < 0.04)
            if is_dead:
                base_daily_demand = 0.0
            else:
                if prod["abc_class"] == "A":
                    base_daily_demand = random.uniform(4.0, 14.0)
                elif prod["abc_class"] == "B":
                    base_daily_demand = random.uniform(1.5, 5.5)
                else:
                    base_daily_demand = random.uniform(0.3, 2.0)

            # Generate 180 days of sales
            if base_daily_demand > 0:
                for d_offset in range(180):
                    dt = START_DATE + timedelta(days=d_offset)
                    # Lower volume on Sundays
                    dow_mult = 0.25 if dt.weekday() == 6 else (0.7 if dt.weekday() == 5 else 1.05)
                    lam = base_daily_demand * dow_mult
                    qty = np.random.poisson(lam)
                    if qty > 0:
                        sales_rows.append({
                            "txn_id": f"TXN-{txn_counter}",
                            "txn_date": dt.strftime("%Y-%m-%d"),
                            "sku_id": sku,
                            "warehouse_id": wh_id,
                            "qty_sold": int(qty),
                            "unit_price_inr": round((prod["unit_cost_inr"] if pd.notna(prod["unit_cost_inr"]) else 500.0) * random.uniform(1.18, 1.32), 2),
                        })
                        txn_counter += 1

            # Generate 6-10 historical PO receipts to capture real lead-time variation
            n_pos = random.randint(6, 10)
            for _ in range(n_pos):
                order_dt = START_DATE + timedelta(days=random.randint(0, 155))
                actual_lt = max(1, int(round(np.random.normal(lt_nom, lt_sd))))
                # Occasional supplier delay spike
                if random.random() < 0.08:
                    actual_lt += random.randint(3, 7)
                receipt_dt = order_dt + timedelta(days=actual_lt)
                po_qty = max(10, int(round(base_daily_demand * lt_nom * random.uniform(1.2, 2.2)))) if base_daily_demand > 0 else random.choice([10, 20, 25])
                po_rows.append({
                    "po_number": f"PO-{po_counter}",
                    "sku_id": sku,
                    "supplier_id": sup_id,
                    "warehouse_id": wh_id,
                    "order_date": order_dt.strftime("%Y-%m-%d"),
                    "receipt_date": receipt_dt.strftime("%Y-%m-%d"),
                    "qty_ordered": po_qty,
                    "qty_received": po_qty,
                    "actual_lead_time_days": actual_lt,
                })
                po_counter += 1

            # Current inventory snapshot as of AS_OF_DATE
            if base_daily_demand == 0:
                on_hand = random.randint(15, 120)
            else:
                # Mix of healthy, low/reorder-needed, and stocked-out items
                regime = random.choices(["healthy", "reorder", "stockout", "overstock"], weights=[0.48, 0.24, 0.16, 0.12])[0]
                if regime == "stockout":
                    on_hand = 0
                elif regime == "reorder":
                    on_hand = max(1, int(round(base_daily_demand * lt_nom * random.uniform(0.3, 0.95))))
                elif regime == "healthy":
                    on_hand = max(2, int(round(base_daily_demand * lt_nom * random.uniform(1.4, 2.8))))
                else:
                    on_hand = max(10, int(round(base_daily_demand * lt_nom * random.uniform(4.0, 7.5))))

            inv_rows.append({
                "snapshot_date": AS_OF_DATE.strftime("%Y-%m-%d"),
                "sku_id": sku,
                "warehouse_id": wh_id,
                "qty_on_hand": on_hand,
                "qty_reserved": random.randint(0, min(5, max(0, on_hand))),
                "qty_on_order": random.choice([0, 0, 0, 20, 50]) if on_hand < base_daily_demand * lt_nom else 0,
            })

    sales_df = pd.DataFrame(sales_rows)
    inv_df = pd.DataFrame(inv_rows)
    po_df = pd.DataFrame(po_rows)

    # Inject edge-case negative stock on 6 inventory rows
    neg_idx = inv_df.sample(6, random_state=SEED + 1).index
    inv_df.loc[neg_idx, "qty_on_hand"] = [-3, -11, -2, -7, -1, -5]

    # Inject 3 duplicate rows in inventory_snapshot_raw
    dups = inv_df.sample(3, random_state=SEED + 2)
    inv_df = pd.concat([inv_df, dups], ignore_index=True)

    # Inject 2 bad/future dates in sales_transactions_raw
    bad_idx = sales_df.sample(2, random_state=SEED + 3).index
    sales_df.loc[bad_idx[0], "txn_date"] = "2027-03-10"
    sales_df.loc[bad_idx[1], "txn_date"] = "invalid-date"

    return sales_df, inv_df, po_df


def main():
    suppliers_df = build_suppliers()
    products_df = build_products()
    warehouses_df = pd.DataFrame(WAREHOUSES, columns=["warehouse_id", "warehouse_name", "region"])
    sales_df, inv_df, po_df = build_sales_and_inventory(products_df, suppliers_df)

    suppliers_df.to_csv(os.path.join(RAW_DIR, "suppliers_raw.csv"), index=False)
    products_df.to_csv(os.path.join(RAW_DIR, "products_raw.csv"), index=False)
    warehouses_df.to_csv(os.path.join(RAW_DIR, "warehouses_raw.csv"), index=False)
    sales_df.to_csv(os.path.join(RAW_DIR, "sales_transactions_raw.csv"), index=False)
    inv_df.to_csv(os.path.join(RAW_DIR, "inventory_snapshot_raw.csv"), index=False)
    po_df.to_csv(os.path.join(RAW_DIR, "po_receipts_raw.csv"), index=False)

    print(f"Generated raw datasets in {RAW_DIR}:")
    print(f"  suppliers: {len(suppliers_df)} rows")
    print(f"  products:  {len(products_df)} rows")
    print(f"  sales:     {len(sales_df)} rows")
    print(f"  inventory: {len(inv_df)} rows")
    print(f"  po_recpts: {len(po_df)} rows")


if __name__ == "__main__":
    main()
