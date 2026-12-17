# Insights Summary

**As-Of Date:** `2026-12-15` | **Scope:** 200 SKU-Warehouse pairs across 60 SKUs, 4 warehouses, 12 suppliers, 24,365 sales transactions (93,464 units sold; INR 153,258,948.69 revenue over 180 days), and 1,597 PO receipts.

## 1. Executive Snapshot
- **Total On-Hand Inventory Value:** INR 11,695,559.46
- **Stock-Out Pairs:** 34 of 200 (17.0%)
- **Reorder Alert Pairs (`qty_on_hand_clean <= ROP` & active demand):** 100 of 200 (50.0%, comprising 33 active Stock-Outs + 67 Reorder Needed)
- **Total Shortfall:** 1,840 units (INR 2,372,075.29 replenishment exposure)
- **Dead Stock (Zero Sales in 180 Days):** 25 pairs holding INR 1,950,368.42 (16.7% of total inventory value)

## 2. Warehouse Breakdown

| Warehouse | Pairs | Stock-Outs | Reorder Alerts | Inventory Value (INR) | Avg Stock Cover (Days) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `WH-BLR` Bengaluru Central | 49 | 8 | 24 | 1,565,636.20 | 12.19 |
| `WH-CHN` Chennai Sriperumbudur | 48 | 11 | 24 | 3,206,553.37 | 11.86 |
| `WH-DEL` Gurugram Hub | 53 | 9 | 31 | 2,967,207.56 | 12.57 |
| `WH-PUN` Pune Chakan | 50 | 6 | 21 | 3,956,162.33 | 13.87 |

- **Chennai (`WH-CHN`)** has the highest stock-out count (11 of 48 pairs, 22.9%) and the lowest average stock cover (11.86 days), plus 3 of the 6 negative-stock ERP anomalies.
- **Gurugram (`WH-DEL`)** carries the highest reorder alert load (31 of 53 pairs, 58.5%).

## 3. Category & ABC Class Exposure
- **Highest Stock-Out Categories:** `Cables & Wiring` (7 stock-outs, 11 alerts) and `Bearings` (6 stock-outs, 16 alerts).
- **Highest Inventory Value Categories:** `Switchgear` (INR 3,664,519.35) and `Cables & Wiring` (INR 2,587,872.65).
- **ABC Class A Items:** Only 2 stock-outs and 9 reorder alerts across 27 pairs, but single-item shortfall exposure is concentrated here (e.g., `MRO-1034` MCCB 100A 3-Pole 25kA at `WH-DEL` accounts for INR 379,300.20 of shortfall alone).

## 4. Top 5 Replenishment Priorities by Shortfall Value

| SKU | Description | Warehouse | ABC | On-Hand | ROP | Shortfall Units | Exposure (INR) |
| :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: |
| `MRO-1034` | MCCB 100A 3-Pole 25kA | `WH-DEL` | A | 66 | 155 | 89 | 379,300.20 |
| `MRO-1047` | Wafer Butterfly Valve 3 Inch EPDM | `WH-BLR` | B | 13 | 62 | 49 | 152,045.53 |
| `MRO-1052` | Angle Grinder 4 Inch 850W GWS800 | `WH-CHN` | B | 0 | 44 | 44 | 149,184.64 |
| `MRO-1053` | SDS-Plus Hammer Drill 20mm | `WH-DEL` | C | 0 | 24 | 24 | 147,362.16 |
| `MRO-1013` | Cat6 UTP Shielded Cable Box 305m | `WH-CHN` | A | 104 | 125 | 21 | 137,843.58 |

## 5. Supplier Lead-Time Variability
- **Festo Pneumatics India (`SUP-106`)**: Actual average lead time is 13.57 days vs 12.0 nominal (std dev 4.25 days, max 25 days), with 39% on-time delivery against nominal lead time.
- **Audco Valves & Fittings (`SUP-108`)**: Actual average 9.84 days vs 9.0 nominal (43% on-time).
- **Unbrako Fasteners Ltd (`SUP-103`)** and **Supreme PVC & Piping (`SUP-112`)** show the tightest delivery reliability (64% on-time, std dev 1.86 days).

## 6. Recommended Actions
1. **Immediate PO Release:** Expedite replenishment for the top 5 shortfall exposures (INR 965,736.11 combined—40.7% of total shortfall exposure).
2. **Chennai ERP Cycle Count:** Audit `MRO-1017`, `MRO-1020`, and `MRO-1023` at `WH-CHN` (plus `MRO-1011`, `MRO-1024`, `MRO-1057`) to resolve negative on-hand balances.
3. **Supplier Buffer Adjustment:** Keep dynamic $\sigma_L$ in ROP calculations for `SUP-106` and `SUP-108` rather than reverting to nominal lead times.
4. **Dead Stock Liquidation / Inter-Warehouse Transfer:** Review the 25 dead-stock pairs (INR 1,950,368.42) for inter-warehouse transfer or supplier buyback.
