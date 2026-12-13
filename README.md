# Olist E-Commerce Sales & Customer Behaviour Analysis

This project analyzes **99,441 orders from the Brazilian Olist e-commerce dataset (2016–2018)** to uncover sales trends, customer purchasing behaviour, product performance, payment preferences and delivery experience.

The project covers:
- **ETL Process:** Cleaning, transforming and loading eight source tables into SQLite using Python and Pandas.
- **SQL Analysis:** Analyzing sales, customer behaviour, payments and operational performance.
- **Customer Analytics:** RFM segmentation and monthly cohort retention analysis.
- **Interactive Dashboard:** Visualizing business KPIs and analytical findings using Plotly.

---

## 🛠 Tools and Technologies Used

- **Programming:** Python, SQL
- **Libraries:** Pandas, NumPy, Plotly
- **Database:** SQLite
- **Platforms:** Google Colab, Jupyter Notebook, GitHub
- **Data Source:** [Brazilian E-Commerce Public Dataset by Olist — Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

---

## 📂 Project Structure

### 1. Data Cleaning & ETL

**Objective:** Prepare reliable data for analysis while preserving the correct level of detail for orders, items and payments.

- Cleaned and integrated eight source tables.
- Checked missing values, duplicate records and referential integrity.
- Created analysis-ready fact tables and exported summary results.

**Files:** [`Olist_Analysis.ipynb`](Olist_Analysis.ipynb), [`pipeline.py`](pipeline.py)

### 2. SQL Analysis

**Objective:** Identify trends and business insights using SQL queries, joins, CTEs and window functions.

- **Sales Performance:** Monthly sales trends, order volumes and average order value.
- **Product Performance:** Top-selling categories and regional sales distribution.
- **Payment Analysis:** Payment method usage and payment value shares.
- **Operational Analysis:** Seller activity, delivery performance and customer review scores.

**File:** [`analysis.sql`](analysis.sql)

### 3. Customer Behaviour & Retention

**Objective:** Understand repeat purchasing and identify customer segments for potential targeted campaigns.

- **RFM Analysis:** Rule-based segmentation using recency, frequency and monetary value.
- **Cohort Analysis:** Monthly retention based on customers' first observed delivered purchase.
- **Repeat Purchase Analysis:** Identification of repeat customers and their share of unique buyers.

**Files:** [`rfm_segments.csv`](real_results/rfm_segments.csv), [`cohorts.csv`](real_results/cohorts.csv), [`repeat_purchase.csv`](real_results/repeat_purchase.csv)

### 4. Interactive Dashboard

**Objective:** Communicate business performance and customer insights through clear visualizations.

- Sales trends and key business KPIs.
- Product category and regional performance.
- Payment method distribution and seller activity.
- Customer segmentation, cohort retention and delivery experience.

**Files:** [`dashboard.html`](real_results/dashboard.html), [`dashboard.py`](dashboard.py)

Download the HTML dashboard and open it in a browser to explore the interactive charts. GitHub's normal file preview does not execute HTML.

A supplementary [Power BI implementation guide](POWER_BI_GUIDE.md) is included. The adapted Power BI report itself is not distributed pending verification and reuse permission.

---

## 📊 Key Findings

| Business Metric | Result |
|---|---:|
| Total source orders | 99,441 |
| Delivered orders | 96,478 |
| Unique purchasing customers | 93,358 |
| Merchandise sales | R$13,221,498.11 |
| Average merchandise order value | R$137.04 |
| Repeat customers | 2,801 |
| Observed repeat purchase rate | 3.00% |
| Credit card share of payment value | 78.46% |
| Late delivery rate | 6.77% |
| Average order review score | 4.16 / 5 |

### Key Insights

- **Regional Performance:** São Paulo recorded the highest merchandise sales (R$5.07 million).
- **Product Performance:** Health and beauty was the leading category by merchandise sales (R$1.23 million).
- **Customer Retention:** Seven RFM segments were identified, including 14,403 recent high-spend customers.
- **Payment Behaviour:** Credit cards accounted for 78.46% of recorded payment value.
- **Customer Experience:** On-time deliveries received an average review score of 4.29/5, compared with 2.27/5 for late deliveries.
- **Sales Trends:** Monthly merchandise sales increased through much of 2017, peaking in November 2017.

---

## 💡 Business Recommendations

1. **Customer Retention:** Test targeted repeat-purchase campaigns for recent high-spend customers.
2. **Marketing Strategy:** Investigate high-performing product categories and regions when planning campaigns.
3. **Payment Experience:** Consider monitoring payment completion and checkout friction in future analyses.
4. **Operational Efficiency:** Investigate late deliveries and their association with customer satisfaction.

These are proposed business actions, not measured improvements.


