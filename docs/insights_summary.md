# Insights Summary

Based on the `2026-12-15` snapshot covering 200 SKU-warehouse positions across 60 industrial SKUs and 1,597 PO receipts:

1. **Immediate stock-out exposure:** 34 of 200 positions (17.0%) are at zero or negative stock, and another 67 positions sit below their dynamic reorder point. Clearing the full shortfall across all alerted items requires roughly ₹23.72 lakh (`₹2,372,075.29`) in replenishment orders.
2. **Chennai carries the highest stock-out rate:** Chennai Sriperumbudur has 11 stock-outs out of 48 stocked items (22.9%), followed by Gurugram (9 of 53), Bengaluru (8 of 49), and Pune (6 of 50).
3. **Cables and Bearings drive category risk:** Cables & Wiring (7 stock-outs) and Bearings (6 stock-outs) account for 38% of all stock-outs despite representing only 26.5% of stocked positions.
4. **Supplier lead-time drift is inflating safety stock:** Across all 12 suppliers, actual delivery times run 0.4 to 1.6 days slower than contract nominal lead times. Festo Pneumatics India averages 13.57 days against a 12-day nominal target (std dev 4.25 days, 39% on-time), while Audco Valves averages 9.84 days against 9 days (43% on-time).
5. **Capital locked in dead stock:** 25 active inventory positions had zero sales over the past 180 days, tying up `₹1,950,368.42` (16.7% of total ₹1.17 Cr on-hand value). Reallocating or liquidating those 25 positions would nearly cover the ₹23.72 lakh replenishment bill.
6. **ERP negative balances need cycle counts:** Six SKU-warehouse rows showed negative on-hand stock (`-1` to `-11` units), pointing to unposted GRNs or backflush timing gaps that should be reconciled before the next MRP run.
