# Data Dictionary — ecommerce_sales.csv

Each row represents **one order line** (one product within one order — an
order with 3 different products will produce 3 rows sharing the same Order ID
prefix pattern, though in this generated version each Order ID is unique per
line for simplicity).

| Column | Type | Description |
|---|---|---|
| **Order ID** | string | Unique identifier for the order/order-line, e.g. `ORD-100042`. |
| **Customer ID** | string | Unique identifier for the customer, e.g. `CUST-01534`. Used to track repeat purchase behavior. |
| **Customer Segment** | string | Business classification of the customer: `Consumer`, `Corporate`, or `Small Business`. Useful for segment-level profitability analysis. |
| **Order Date** | date (YYYY-MM-DD) | Date the order was placed. |
| **Ship Date** | date (YYYY-MM-DD) | Date the order shipped. `Ship Date - Order Date` gives fulfillment time. |
| **Ship Mode** | string | Shipping method: `Standard`, `Express`, or `Same-Day`. |
| **Product** | string | Name of the specific product purchased. |
| **Category** | string | Product category, e.g. `Electronics`, `Clothing`, `Home & Kitchen`. |
| **Region** | string | Sales region of the customer: `North`, `South`, `East`, `West`, `Central`. |
| **Quantity** | integer | Number of units purchased in this order line. |
| **Price** | float | Unit price of the product (before discount), in USD. |
| **Discount** | float (0–1) | Discount rate applied to this order line (e.g. `0.10` = 10% off). May contain nulls (simulates real-world missing data). |
| **Sales** | float | Final revenue for this line = `Price × Quantity × (1 − Discount)`. |
| **Profit** | float | Estimated profit for this line = `Sales − Cost`, where cost is derived from a category-specific cost ratio. |

## Derived / Calculated Fields You Should Build During Analysis
- **Gross Margin %** = `Profit / Sales`
- **Fulfillment Days** = `Ship Date − Order Date`
- **Order Month / Quarter / Year** = extracted from `Order Date`
- **Customer Lifetime Value (CLV)** = sum of `Sales` per `Customer ID`
- **RFM Scores** — Recency (days since last order), Frequency (order count), Monetary (total spend) per customer

## Known Data Quality Issues (Intentional)
These were injected on purpose so the project can demonstrate a real cleaning
process:
- `Discount` has ~0.7% missing values (nulls)
- `Region` has some inconsistent casing (e.g. `north` instead of `North`)
- `Quantity` has a small number of invalid negative values
- 15 fully duplicated rows exist in the raw file

A cleaning script should: impute or flag missing discounts, standardize text
casing, remove/correct invalid quantities, and drop duplicates — all logged
so the cleaning steps are auditable.
