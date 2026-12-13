# Olist E-Commerce Sales Analysis - Python, SQL and Data Visualization Project

This project analyzes **Olist's Brazilian e-commerce sales data (2016–2018)** to uncover insights into customer behaviour, product performance, geographic trends, payment preferences and delivery experience. The project involves:

- **ETL Process**: Extracting, cleaning, transforming and loading data from eight CSV tables into SQLite using Python and Pandas.
- **SQL Analysis**: Analyzing sales trends, customer purchasing behaviour, payment patterns and seller performance.
- **Interactive Dashboard**: Visualizing key business metrics, customer segmentation and retention using Plotly.

---

## 🛠 Tools and Technologies Used

- **Programming**: Python, SQL
- **Libraries**: Pandas, NumPy, Plotly
- **Database**: SQLite
- **Visualization**: Plotly (Power BI implementation guide also included)
- **Platform**: Google Colab, Jupyter Notebook
- **Data Source**: [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

---

## Project Structure

The project is organized into three main components:

### **1. Data Cleaning & ETL**

**Objective**: Prepare reliable, analysis-ready data for business analysis.

**Key Processes**:
- Data cleaning, missing-value checks and duplicate detection.
- Integration of customer, order, product, seller, payment and review data.
- Creation of fact tables and export of analytical results.

**Files**:
- [`Olist_Analysis.ipynb`](Olist_Analysis.ipynb)
- [`pipeline.py`](pipeline.py)

### **2. SQL Analysis & Customer Analytics**

**Objective**: Identify business trends and customer purchasing patterns using SQL and Python.

**Key Analyses**:
- **Customer Behaviour**: Repeat purchase rates, RFM segmentation and monthly cohort retention.
- **Product Performance**: Top-selling categories and monthly merchandise sales.
- **Seller Insights**: Order volumes, regional performance and delivery outcomes.
- **Payment Analysis**: Payment methods and their share of recorded payment value.

**Files**:
- [`analysis.sql`](analysis.sql)
- [`real_results/`](real_results/) — Analytical summary files.

### **3. Interactive Dashboard**

**Objective**: Present key metrics and business insights through interactive visualizations.

**Key Visualizations**:
- **Sales Performance**: Merchandise sales, delivered orders and average order value.
- **Customer Segmentation**: RFM segments and cohort retention heatmap.
- **Product & Regional Trends**: Leading product categories and customer states.
- **Customer Experience**: Delivery performance, review scores and payment patterns.

**Files**:
- [`dashboard.html`](real_results/dashboard.html) — Download and open in a browser.
- [`dashboard.py`](dashboard.py) — Dashboard generation script.
- [`POWER_BI_GUIDE.md`](POWER_BI_GUIDE.md) — Supplementary Power BI implementation guide; the adapted PBIX report is not included pending verification and reuse permission.

---

## 📊 Key Features of the Analysis

### **Business KPIs**

| Metric | Result |
|---|---:|
| Source orders | 99,441 |
| Delivered orders | 96,478 |
| Unique delivered-order customers | 93,358 |
| Merchandise sales | R$13.22 million |
| Average merchandise order value | R$137.04 |
| Observed repeat customer rate | 3.00% |
| Credit card share of payment value | 78.46% |
| Late delivery rate | 6.77% |
| Average order review score | 4.16/5 |

### **Key Insights**

- **Regional Performance**: São Paulo led merchandise sales at R$5.07 million.
- **Product Performance**: Health and beauty was the leading category at R$1.23 million.
- **Customer Retention**: Seven RFM segments, including 14,403 recent high-spend customers, were identified.
- **Sales Trends**: Monthly merchandise sales peaked in November 2017.
- **Customer Experience**: On-time orders averaged 4.29/5 in reviews, compared with 2.27/5 for late orders.

---

## Benefits of the Project

1. **Customer Retention**: Identify customer segments for targeted repeat-purchase campaigns.
2. **Marketing Strategy**: Support campaign planning using category and regional sales trends.
3. **Operational Efficiency**: Identify delivery reliability and customer experience improvement opportunities.
4. **Data-Driven Decisions**: Communicate business performance through KPIs and interactive visualizations.

These are potential business applications, not measured improvements.

---

## How to Run the Project

1. Download the original dataset from Kaggle.
2. Open `Olist_Analysis.ipynb` in Google Colab and run the cells with `MODE = 'real'`.
3. Upload the dataset ZIP when prompted and download the generated results.
4. Open `dashboard.html` in a browser. Dependencies for local execution are listed in `requirements.txt`.

---

## Data Notes & Attribution

The main analysis covers delivered orders; order-status analysis covers all source orders. Merchandise sales exclude freight and are not profit or net revenue. Repeat rates are limited to the observed period; cohort censoring applies. Findings are descriptive, not causal. The [data quality audit](real_results/data_quality.csv) records one missing delivered-order payment and 276 payment discrepancies above BRL 0.02. SQL outputs and RFM summaries were reconciled against the exported database; three synthetic-fixture tests passed. Raw-data ETL was not independently rerun during packaging.

Data credit: Olist. An example Olist sales analysis project inspired the scope; its original SQL and Power BI report are not redistributed. Code developed with AI assistance. No affiliation with Olist or American Express is implied.
