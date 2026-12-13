# Olist E-Commerce Sales & Customer Behaviour Analysis

**Status:** Real-data analysis executed in Google Colab. The included summary CSVs and interactive HTML dashboard are from the real-data run. The ten named SQL outputs and RFM segments were reconciled against the exported SQLite database; three synthetic-fixture tests passed. The original raw dataset was not independently reprocessed during this packaging review. A supplementary Power BI report is not distributed pending verification and reuse permission.

## Business objective

Measure delivered-order sales, customer repeat purchasing, product and payment mix, and delivery experience in the historical Brazilian marketplace dataset. Produce decision-ready outputs without inflating order counts or treating payment records as separate orders.

## Source and attribution

Original data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), anonymized commercial data covering approximately 100,000 orders in 2016–2018. Follow the dataset's current terms and credit Olist. Raw commercial data is not redistributed here. An example Olist sales analysis project inspired the scope. Its SQL and Power BI files were reviewed but are not included in the separate Python/SQL implementation. A supplementary report adapted from that example is not distributed here pending attribution, permission and metric verification. No affiliation with Olist or American Express is implied.

## Real-data findings

The following values are from the included real-data results. The main analysis covers delivered orders; the order status analysis covers all orders. Currency is Brazilian reais (BRL).

| Metric | Result |
|---|---:|
| Source orders | 99,441 |
| Delivered orders | 96,478 |
| Unique delivered-order customers | 93,358 |
| Merchandise sales | R$13,221,498.11 |
| Average merchandise order value | R$137.04 |
| Observed repeat customers | 2,801 |
| Observed repeat customer rate | 3.00% |
| Credit card share of payment value | 78.46% |
| Late delivery rate (96,470 observed deliveries) | 6.77% |
| Average order review score | 4.16 / 5 |

### Insights and suggested business actions

- Health and beauty led product categories by merchandise sales (R$1.23M); Sao Paulo led customer states (R$5.07M). Investigate category and regional performance when planning campaigns.
- Credit cards accounted for 78.46% of recorded payment value. Consider monitoring payment completion and checkout friction; this dataset does not identify card networks or measure checkout conversion.
- Seven rule-based RFM segments were identified. The recent high-spend segment contained 14,403 customers. Test tailored repeat-purchase campaigns rather than assuming they will increase retention.
- On-time deliveries averaged 4.29/5 in order reviews versus 2.27/5 for late deliveries. Investigate delivery reliability and customer experience; the association does not establish causality.
- Monthly merchandise sales increased through much of 2017, with a peak in November 2017. Partial edge months and low early volumes make some growth rates unstable.

## View the dashboard

Download `real_results/dashboard.html` and open it in a web browser. GitHub does not execute HTML directly in its normal file preview.

## Run in Google Colab (beginner-friendly)

1. Open https://colab.research.google.com/ and upload `Olist_Analysis.ipynb`.
2. Run cells in order. The saved notebook is set to `MODE = 'real'`; optionally switch to `demo` for a smoke test, then use `MODE = 'real'` and upload the original Kaggle dataset ZIP when prompted.
3. Read the audit, KPIs, SQL outputs and limitations. Download the generated result ZIP. Open `dashboard.html` in a browser.
4. Use the real output CSVs and `POWER_BI_GUIDE.md` to construct a Power BI Desktop report. Publish only verified real results and describe your actual contribution.

## Run locally

```bash
pip install -r requirements.txt
python demo_fixture.py
python -m unittest test_pipeline -v
python pipeline.py --data demo_data --out outputs/demo --mode demo
python dashboard.py --out outputs/demo
# Real run: extract Kaggle dataset CSVs into data/raw first
python pipeline.py --data data/raw --out outputs/real --mode real
python dashboard.py --out outputs/real
```

## Project design

| File | Purpose |
|---|---|
| `Olist_Analysis.ipynb` | Self-contained guided notebook, demo and real data modes |
| `pipeline.py` | Pandas cleaning, validation, fact tables, SQLite analysis, RFM, exports |
| `analysis.sql` | Ten named SQL analyses using CTEs, window functions and grouped joins |
| `dashboard.py` | Offline interactive Plotly dashboard generation |
| `demo_fixture.py`, `test_pipeline.py` | Deterministic synthetic inputs and automated smoke tests |
| `POWER_BI_GUIDE.md` | Power BI relationships, DAX, visuals and validation steps |
| `real_results/` | Real-data aggregate CSVs, metadata and offline HTML dashboard |
| `requirements.txt`, `.gitignore` | Dependencies and exclusions for generated/raw files |

Eight source tables are required: orders, customers, order items, payments, reviews, products, sellers and category translations. Geolocation is intentionally omitted; state-level analysis uses customer and seller records. Each `order_fact` row is a delivered order. Each `item_fact` row is a delivered order item. Payment rows are kept separate; no many-to-many fan-out. Review records are averaged at order level. Untranslated categories retain their original name. Exact duplicates are removed; conflicting keys/orphans fail validation. Missing delivery and review dates/scores are not imputed. Missing item values for delivered orders cause the pipeline to stop rather than silently understate sales. Missing payments and discrepancies are reported in the audit.

## Metric definitions and limitations

- Merchandise sales = sum of delivered item prices, in BRL; excludes freight and is not net company revenue, margin or profit. AOV = merchandise sales / delivered orders.
- Buyers = distinct `customer_unique_id`, not `customer_id` (order-specific). Repeat buyers have 2+ delivered orders observed in the chosen period.
- RFM = recency days since last observed purchase (as-of last delivered purchase + 1 day), frequency = delivered orders, monetary = observed item spend. Recency/monetary percentile scores preserve ties; frequency uses repeat vs one-time. Segments are descriptive heuristics, not ML or predicted CLV.
- Cohort = first observed delivered purchase month. Monthly retention = active cohort buyers / original cohort size. Observed no-activity cells are zero; future cells are excluded. Historical left truncation and right censoring, partial edge months and low repeat rates limit interpretation.
- Late delivery compares actual and promised calendar dates, not timestamps; denominator excludes missing/invalid dates. Review averages exclude missing scores. Seller delivery reflects order outcomes, not isolated seller performance. Payment method order counts can overlap for split payments; payment value shares do not.
- Delivery/review and spending patterns are observational; they do not establish causal effects. No cost data, true CLV, profit, or prediction is claimed.

## Validation and next steps

The synthetic fixture deliberately includes canceled orders, multiple items, split payments, duplicate input rows, repeated buyers, missing delivery dates/reviews, and untranslated categories. Three automated tests cover end-to-end totals, duplicate key errors and orphan key errors. The exported data quality report shows zero orphan keys in the reported checks, zero missing delivered-order item values, one delivered order missing payment value and 276 delivered orders with a payment discrepancy greater than BRL 0.02. These exceptions are disclosed, not assumed to be fraud or resolved errors. Eight delivered orders lack an observed delivery classification. The ten named SQL outputs and RFM segment summary were reconciled against the supplied SQLite database; the raw-data ETL was not independently rerun. Do not claim synthetic test numbers as real Olist findings. This code was generated with AI assistance; review, understand and run it yourself before presenting it in an interview.
