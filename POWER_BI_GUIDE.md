# Power BI Desktop build guide

This is a build specification, not a completed `.pbix`. Use the **real** output folder after running the notebook with actual Olist CSV files. Power BI Desktop requires Windows. The original uploaded PBIX is not part of this rebuild.

## 1. Import and model

Get Data → Text/CSV: `order_fact.csv`, `item_fact.csv`, `payment_fact.csv`, `rfm_customers.csv`, `cohorts.csv`, `sellers.csv` (seller summary) and `order_status.csv` (all statuses summary). Set `order_fact[purchase_date]` to Date; set amounts to fixed decimal/currency with BRL format. Ensure IDs are text. Set counts to whole numbers. Do not sum precomputed percentages.

Create 1-to-many relationships, single direction, from `order_fact[order_id]` to `item_fact[order_id]` and `payment_fact[order_id]`. Create a calendar:

```dax
Calendar = CALENDAR(MIN(order_fact[purchase_date]), MAX(order_fact[purchase_date]))
```

Add `YearMonth = FORMAT('Calendar'[Date], "yyyy-MM")` as a calculated column and mark Calendar as the date table. Relate `Calendar[Date]` (1) to `order_fact[purchase_date]` (*). Use `Calendar[YearMonth]` and `order_fact[customer_state]` for slicers on the first two pages. Category and payment filters do not propagate backward to order-level metrics: keep those on separate visual sections. RFM, cohorts, seller summary and order-status summary are static full-period exports; do not imply they respond to date/state slicers.

## 2. Measures (create separately)

```dax
Delivered Orders = DISTINCTCOUNT(order_fact[order_id])
Unique Customers = DISTINCTCOUNT(order_fact[customer_unique_id])
Merchandise Sales BRL = SUM(order_fact[item_value])
Freight BRL = SUM(order_fact[freight_value])
Payments BRL = SUM(payment_fact[payment_value])
AOV BRL = DIVIDE([Merchandise Sales BRL], [Delivered Orders])
Late Delivery Rate = DIVIDE(SUM(order_fact[late]), COUNT(order_fact[late]))
Average Review = AVERAGE(order_fact[review_score])
Category Sales BRL = SUM(item_fact[price])
Category Orders = DISTINCTCOUNT(item_fact[order_id])
Repeat Customers = COUNTROWS(FILTER(VALUES(order_fact[customer_unique_id]), CALCULATE(DISTINCTCOUNT(order_fact[order_id])) > 1))
Repeat Customer Rate = DIVIDE([Repeat Customers], [Unique Customers])
Payment Share = DIVIDE([Payments BRL], CALCULATE([Payments BRL], REMOVEFILTERS(payment_fact[payment_type])))
```

Format rate measures as percentages and sales as BRL. Repeat rate here uses selected period, while RFM is full period. Do not label merchandise sales as net revenue or profit.

## 3. Page designs

- Executive: cards for delivered orders, unique customers, merchandise sales, AOV and late delivery rate. Line chart month vs merchandise sales; bar chart state vs sales.
- Products & payments: category bar chart (Category Sales BRL), payment type bar chart (Payments BRL or Payment Share), delivery status/review if desired using a calculated status column in order_fact. Month/state slicers apply through relationships.
- Customer retention (fixed period): RFM segment vs count of customer IDs; matrix of cohort rows, month_index columns and retention_pct (use MAX at cell level; disable totals). Apply conditional formatting. Add repeat customer rate on executive page for dynamic period.
- Operations (fixed period): top seller summary by merchandise_brl, average order delivery days and late rate, clearly labelled order-level proxies; order_status bar chart uses all orders.

## 4. Verify before publishing

Clear slicers; reconcile cards with `kpis.csv` and `repeat_purchase.csv`. Compare category sales with the same merchandise total. Confirm monthly filters update only intended visuals. Check blank delivery/review values are not interpreted as zero. Save the PBIX yourself, then export a PDF or screenshots. Do not use synthetic demo results in a real-data portfolio.
