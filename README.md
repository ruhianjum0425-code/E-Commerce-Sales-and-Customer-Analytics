# E-Commerce Sales & Customer Analytics

**A full-funnel analysis of sales performance, customer behavior, and retention for a mid-size online retailer — from raw transactional data to actionable business recommendations.**

Author: **RuhiAnjum**  Tool:Python, Pandas, Numpy, Power BI, Jupyter Notebook, Git & Github


Data:E-Commerce_Sales.CSV (12k rows)


![Python](https://img.shields.io/badge/Python-3.12-blue) ![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458) ![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-11557c) ![Status](https://img.shields.io/badge/Status-Complete-success)

---

## Project Objective

Simulate the role of a data analyst embedded in an e-commerce company's growth team. The goal is to turn raw order-level data into a decision-ready story that answers four core business questions:

1. **How is the business performing over time**, and where is growth coming from?
2. **Which products, categories, channels, and regions** actually drive revenue and profit?
3. **Who are our customers**, how loyal are they, and where is the biggest revenue risk?
4. **What should the business do next** — concretely — to grow revenue and retention?

The project is designed to mirror a real analytics workflow: data generation/ingestion → cleaning → KPI definition → exploratory & segmentation analysis → visualization → business storytelling.

> **Note on data:** No public e-commerce transaction dataset with the right shape (customers, orders, line items, channels, regions, over a multi-year window) was available, so a **synthetic but behaviorally realistic dataset** was generated programmatically (see [`generate_data.py`](generate_data.py)). It encodes real-world patterns on purpose — holiday seasonality, a small high-value customer segment, natural churn curves, discounting, and cancellations/returns — so the analysis techniques below transfer directly to a real production dataset.

---

##  Tools & Tech Stack

| Purpose | Tool |
|---|---|
| Data generation & wrangling | Python, **Pandas**, NumPy |
| Analysis (RFM, cohort, trend) | Pandas, NumPy |
| Visualization | **Matplotlib** |
| Environment | Jupyter-style scripted analysis (`.py`), reproducible end-to-end |
| Data storage | CSV (star-schema style: customers, products, orders, order_items) |

---

##  Project Structure

```
ecommerce_project/
├── data/
│   ├── customers.csv              # 1,012 customers: region, channel, signup date
│   ├── products.csv                # 48 SKUs across 6 categories
│   ├── orders.csv                  # 4,643 orders: status, total, region, channel
│   ├── order_items.csv             # 7,103 line items: qty, price, discount, cost
│   ├── rfm_segment_summary.csv     # Output: RFM segment table
│   ├── category_performance.csv    # Output: category revenue/profit table
│   └── channel_performance.csv     # Output: acquisition channel table
├── charts/
│   ├── 01_monthly_revenue_trend.png
│   ├── 02_revenue_by_category.png
│   ├── 03_top_products.png
│   ├── 04_rfm_segments.png
│   ├── 05_cohort_retention.png
│   ├── 06_channel_performance.png
│   └── 07_regional_revenue.png
├── generate_data.py                # Synthetic dataset generator
├── analysis.py                     # Full analysis pipeline (KPIs → charts)
├── analysis_log.txt                # Plain-text log of every computed metric
└── README.md
```

---

##  Methodology

**1. Data modeling.** Built a lightweight star schema — `customers`, `products`, `orders`, `order_items` — so revenue can always be traced from a line item back to a customer, product, channel, and region.

**2. Data quality rules.** Only orders with status `Delivered` are counted toward revenue, AOV, and profit KPIs. `Cancelled` and `Returned` orders are tracked separately as operational-quality metrics rather than netted silently out of revenue, so the funnel stays honest.

**3. KPI framework.** Defined a standard e-commerce KPI set (below) computed consistently across the full 2024–2025 window.

**4. Customer segmentation (RFM).** Scored every customer on **Recency, Frequency, and Monetary** value (quintile-based, 1–5 each), then mapped scores to six business-readable segments: *Champions, Loyal Customers, At Risk, Lost/Churned, Needs Attention, New/Promising.*

**5. Cohort retention analysis.** Grouped customers by the month of their first purchase and tracked what % of each cohort returned in each subsequent month — the standard way to separate "are we retaining customers" from "are we just adding new ones."

**6. Channel & regional attribution.** Rolled revenue, AOV, and revenue-per-customer up by acquisition channel and region to evaluate marketing efficiency, not just marketing volume.

---

##  Key KPIs (2024–2025, Delivered Orders Only)

| KPI | Value |
|---|---|
| **Total Revenue** | $439,621 |
| **Total Profit** | $185,505 (**42.2% gross margin**) |
| **Total Delivered Orders** | 3,700 |
| **Paying Customers** | 963 of 1,012 registered (95.2%) |
| **Average Order Value (AOV)** | $118.82 |
| **Repeat Purchase Rate** | 73.8% |
| **Average Customer Lifetime Value (CLV)** | $456.51 |
| **Order Cancellation Rate** | 8.1% |
| **Order Return Rate** | 12.3% |
| **Avg. Month-1 Cohort Retention** | 32.9% |
| **Avg. Month-3 Cohort Retention** | 33.1% |

---

##  Major Findings

### 1. Revenue grew steadily from launch, with a strong holiday effect
![Monthly Revenue Trend](charts/01_monthly_revenue_trend.png)

Monthly revenue climbed from under $1K in early 2024 to a peak of **$48,668 in December 2025**. The trajectory shows two distinct phases: a slow-ramp launch period through mid-2024, followed by a clear acceleration from Q1 2025 onward as the repeat-customer base compounded. **November and December consistently outperform surrounding months**, confirming a real holiday seasonality effect worth planning inventory and marketing spend around.

### 2. Revenue is concentrated in a few categories and SKUs
![Revenue by Category](charts/02_revenue_by_category.png)
![Top Products](charts/03_top_products.png)

**Electronics is the top category** ($125,118 revenue, ~39.7% margin), followed by Sports & Outdoors and Home & Kitchen. At the SKU level, the **Hiking Backpack ($25,625)** is the single highest-revenue product — a signal that a small number of "hero products" are disproportionately responsible for topline results, which is common in e-commerce but also a concentration risk.

### 3. A small "Champions" segment drives nearly half of all revenue
![RFM Segmentation](charts/04_rfm_segments.png)

RFM segmentation shows a textbook Pareto pattern: **Champions are just 19.4% of paying customers but generate 47.8% of total revenue.** Loyal Customers add another 29.3% of revenue from 26% of customers. Combined, the top two loyalty tiers (~45% of customers) generate **over 77% of all revenue** — meaning the business is far more dependent on retention than on new customer acquisition, even though acquisition usually gets the marketing budget.

On the other end, **"Lost/Churned" and "At Risk" together represent ~32% of customers but only ~15% of revenue** — a large, under-monetized base that either needs a win-back campaign or should be deprioritized in favor of the segments above.

### 4. Early retention is the weakest link in the funnel
![Cohort Retention](charts/05_cohort_retention.png)

Cohort analysis shows only **~33% of customers return within their first month**, and retention flattens rather than continuing to decay after that — meaning **the first purchase-to-second-purchase transition is the single biggest leak** in the customer lifecycle. Customers who make it past month one tend to stick around, which points to a clear, high-leverage intervention window (first 30 days post-purchase).

### 5. Paid Search delivers the best return per customer, not the most volume
![Channel Performance](charts/06_channel_performance.png)

Organic Search and Paid Social bring in the most total revenue ($110K and $92K respectively) simply because they drive the most customers. But on a **per-customer basis, Paid Search customers are worth $575** — more than 25% higher than any other channel — despite bringing in the fewest total customers. This is a classic case where topline channel revenue and channel *efficiency* tell different stories.

### 6. Revenue is geographically concentrated
![Regional Revenue](charts/07_regional_revenue.png)

North America and Europe together account for the large majority of revenue, consistent with the customer base's acquisition mix — useful context for any future logistics, localization, or international-expansion decision.

---

##  Business Recommendations

1. **Protect and expand the "Champions" segment first.** With ~19% of customers driving ~48% of revenue, a formal VIP program (early access, loyalty tiers, personalized outreach) will likely have a higher ROI than broad-based acquisition spend.

2. **Build a first-30-day retention flow.** Since Month-1 retention (32.9%) is the biggest drop-off point in the entire customer lifecycle, prioritize a structured onboarding sequence — a second-purchase discount, a post-purchase email/SMS series, or a "complete the set" cross-sell tied to the customer's first order.

3. **Launch a win-back campaign for the At-Risk segment before they become Lost.** At Risk customers (11% of the base, still transacting somewhat recently) are cheaper to re-engage than fully churned customers. A targeted discount or re-engagement email is a natural next test.

4. **Reallocate a portion of acquisition budget toward Paid Search.** It has the highest revenue-per-customer ($575) of any channel; even without more total volume, testing increased Paid Search spend could improve blended CAC efficiency.

5. **Double down on hero products, but investigate over-reliance risk.** The Hiking Backpack and top-10 products should get better inventory prioritization and cross-sell placement — but leadership should also monitor SKU concentration so a single stockout or trend shift doesn't disproportionately hit revenue.

6. **Plan inventory and marketing spend around confirmed Nov/Dec seasonality.** The holiday lift is consistent and large enough to justify earlier inventory commitments and a dedicated Q4 campaign calendar rather than treating each holiday season as a one-off.

7. **Investigate the 12.3% return rate.** This is on the higher end for general e-commerce; a category-level breakdown (not included in this pass) would clarify whether returns cluster in specific product types (e.g., apparel sizing) and are addressable through better product pages or sizing guides.

---

##  Limitations

- **Synthetic data.** The dataset is generated, not observed. While it's built to mirror realistic e-commerce patterns (seasonality, loyalty skew, churn curves), it will not capture idiosyncrasies of any real business — a production version of this analysis should be re-run on actual transactional data.
- **No customer acquisition cost (CAC) data.** Channel "performance" here is revenue-based only; without spend data per channel, true ROI/ROAS can't be calculated — only revenue efficiency per customer.
- **No product-level return reasons.** Returns are flagged at the order level, not broken down by cause (size, defect, changed mind), which limits how actionable the returns finding can be.
- **Simplified cohort window.** Cohort retention is shown for the first 6 months only and later cohorts (2025) naturally have less time to mature, which can understate their long-run retention relative to 2024 cohorts.
- **No statistical significance testing.** Findings (e.g., channel differences, category margins) are descriptive; a production analysis should validate meaningful differences with significance tests before making budget decisions.

---

## Future Improvements

- Incorporate **marketing spend by channel** to compute true CAC, ROAS, and payback period.
- Add a **predictive churn model** (e.g., logistic regression or gradient boosting on RFM + behavioral features) to proactively flag At-Risk customers before they lapse.
- Layer in **market basket analysis** (association rules) to power "frequently bought together" recommendations.
- Build a **live dashboard** (e.g., Tableau, Power BI, or a Plotly/Streamlit app) so these KPIs update automatically instead of being a static report.
- Extend cohort analysis to **12+ months** as more data matures, and segment cohort retention by acquisition channel to see which channels bring the "stickiest" customers.
- Add **A/B test tracking** infrastructure so recommendations above (win-back campaigns, onboarding flows) can be measured rigorously once implemented.

---

##  How to Reproduce

```bash
pip install pandas numpy matplotlib
python generate_data.py    # creates /data
python analysis.py         # creates /charts, analysis_log.txt, and summary CSVs
```

All KPIs and findings in this README are generated directly from `analysis_log.txt` — nothing here is hand-typed from a different run, so the pipeline is fully reproducible end to end.
