# Problem Statement and KPI Definitions

## Problem Statement

Across four regional MRO warehouses (Bengaluru, Pune, Gurugram, and Chennai), stock-outs on fast-moving industrial parts delay maintenance jobs while slow-moving items sit untouched on shelves. Static min/max thresholds in the ERP do not account for supplier delivery delays or day-to-day demand swings, and raw stock snapshots occasionally show negative balances from unposted receipts.

This project builds a repeatable pipeline that cleans raw ERP exports, computes dynamic reorder points using observed demand and lead-time variance, logs replenishment alerts in Oracle PL/SQL, and surfaces warehouse KPIs in Power BI.

## KPI Definitions

| KPI | Formula / Rule | Edge-Case Handling |
| --- | --- | --- |
| Average Daily Demand ($\bar{D}$) | Total units sold over 180 days / 180 | Zero-sale days are included in the 180-day denominator so intermittent items are not overstated. |
| Safety Stock | $1.65 \times \sqrt{\bar{L}\sigma_D^2 + \bar{D}^2\sigma_L^2}$ (95% service level) | Uses observed PO lead-time mean ($\bar{L}$) and std dev ($\sigma_L$); falls back to supplier contract defaults if no PO history exists. |
| Reorder Point (ROP) | $\lceil (\bar{D} \times \bar{L}) + \text{Safety Stock} \rceil$ | Rounded up to whole units for purchasing. |
| Stock Cover Days | $\text{Clean On-Hand} / \bar{D}$ | Set to `NULL` when $\bar{D} = 0$ (`zero_sales_flag = 1`) to avoid divide-by-zero errors. |
| Stock-Out Rate % | Positions with `qty_on_hand_clean = 0` / Total stocked positions | Negative ERP balances are clamped to `0` for stock-out counting and flagged separately (`neg_stock_flag = 1`). |
| Dead Stock Value | Sum of `inventory_value_inr` where 180-day sales = 0 and on-hand > 0 | Isolated from active reorder alerts so buyers do not reorder non-moving items. |
