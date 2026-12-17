# Problem Statement & KPI Definitions

## Business Context
An industrial MRO (Maintenance, Repair, and Operations) distributor operates 4 regional fulfillment warehouses (`WH-BLR` Bengaluru Central, `WH-PUN` Pune Chakan, `WH-DEL` Gurugram Hub, `WH-CHN` Chennai Sriperumbudur) stocking 60 SKUs across 8 categories from 12 suppliers.

Without automated reorder-point (ROP) monitoring, planners face three operational issues:
1. **Unflagged Stock-Outs**: Fast-moving SKUs hit zero on-hand stock before purchase orders are raised.
2. **Lead-Time Blindness**: Static nominal lead times ignore supplier delivery variance (e.g., Festo Pneumatics India averaging 13.57 days vs 12.0 days nominal, max 25 days).
3. **ERP Data Anomalies**: Negative stock balances from unposted goods receipts, duplicate snapshot rows, and zero-sale "dead stock" distort replenishment reports.

## Objective
Build an end-to-end pipeline in Python, Oracle SQL/PL/SQL, and Power BI to:
- Clean raw ERP extracts and log data-quality anomalies.
- Compute dynamic Safety Stock and Reorder Points using both demand and lead-time variability at a 95% cycle service level ($Z = 1.65$).
- Flag stock-outs, reorder alerts, negative-stock audit items, and dead stock consistently across Python, PL/SQL, and Power BI.
- Validate the automated ROP and Stock Cover calculations against a manual 10-item hand check.

## Mathematical & KPI Definitions

| KPI / Metric | Formula / Rule | Edge-Case Handling |
| :--- | :--- | :--- |
| **Average Daily Demand ($\bar{D}$)** | $\frac{\sum \text{qty\_sold}_{180d}}{180}$ | Computed over a full 180-day calendar grid (`2026-06-19` to `2026-12-15`) so zero-sale days are included. |
| **Demand Std Dev ($\sigma_D$)** | Sample std dev ($ddof=1$) of daily demand over 180 days | Zero if no sales occurred in the window. |
| **Average Lead Time ($\bar{L}$)** | Mean of `actual_lead_time_days` from PO receipts | Falls back to `nominal_lead_time_days` from `dim_supplier` if no PO history exists. |
| **Lead-Time Std Dev ($\sigma_L$)** | Sample std dev ($ddof=1$) of `actual_lead_time_days` | Falls back to `expected_lt_std_days` if $\le 1$ PO exists. |
| **Safety Stock ($SS$)** | $\lceil Z \cdot \sqrt{\bar{L}\sigma_D^2 + \bar{D}^2\sigma_L^2} \rceil$, $Z = 1.65$ | Evaluates to 0 when $\bar{D} = 0$ and $\sigma_D = 0$. |
| **Reorder Point ($ROP$)** | $\lceil \bar{D} \cdot \bar{L} + SS_{\text{exact}} \rceil$ | `reorder_alert_flag = 1` only when `zero_sales_flag = 0` and `qty_on_hand_clean <= ROP`. |
| **Stock Cover Days** | $\frac{\text{qty\_on\_hand\_clean}}{\bar{D}}$ (rounded to 1 decimal) | `NULL` / `N/A` when $\bar{D} = 0$ to avoid divide-by-zero. |
| **Stock-Out Flag** | `1` if `qty_on_hand_clean == 0` else `0` | Negative raw ERP stock (`raw_qty_on_hand < 0`) is clamped to `0` and flagged separately (`neg_stock_flag = 1`). |
| **Stock Status** | Precedence: `Stock-Out` -> `Dead Stock` (`zero_sales_flag = 1`) -> `Reorder Needed` (`<= ROP`) -> `Overstock` (`cover > 90d`) -> `Healthy` | Deterministic single-label classification across all layers. |
