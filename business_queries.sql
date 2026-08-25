-- ============================================================
-- business_queries.sql
-- Core business analysis queries for the e-commerce sales dataset.
-- Database: SQLite (see ecommerce.db). Notes flag any syntax that
-- differs on PostgreSQL/MySQL.
--
-- Table: sales  (see schema.sql for full column definitions)
-- ============================================================


-- ------------------------------------------------------------
-- 1. TOTAL SALES & TOTAL PROFIT
-- ------------------------------------------------------------
-- What it does: Adds up every order line to get company-wide totals,
-- plus the overall profit margin (profit as a % of sales).
-- Business insight: The single top-line health check — "how big is the
-- business and how profitable is it overall?" Everything else below
-- breaks this number down into smaller pieces.
-- ------------------------------------------------------------
SELECT
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct,
    COUNT(DISTINCT order_id) AS total_orders
FROM sales;


-- ------------------------------------------------------------
-- 2. MONTHLY REVENUE TREND
-- ------------------------------------------------------------
-- What it does: Groups all sales by calendar month and sums revenue,
-- profit, and order count for each.
-- Business insight: Reveals growth/decline trends, seasonality (e.g. a
-- holiday spike in Nov/Dec), and whether profit is growing in step with
-- sales or falling behind (a sign discounting or costs are creeping up).
-- Note: strftime('%Y-%m', ...) is SQLite syntax.
--   PostgreSQL equivalent: TO_CHAR(order_date, 'YYYY-MM')
--   MySQL equivalent:      DATE_FORMAT(order_date, '%Y-%m')
-- ------------------------------------------------------------
SELECT
    strftime('%Y-%m', order_date) AS order_month,
    ROUND(SUM(sales), 2)  AS monthly_sales,
    ROUND(SUM(profit), 2) AS monthly_profit,
    COUNT(DISTINCT order_id) AS orders
FROM sales
GROUP BY order_month
ORDER BY order_month;


-- ------------------------------------------------------------
-- 3. TOP 10 PRODUCTS BY SALES
-- ------------------------------------------------------------
-- What it does: Ranks every product by total revenue generated,
-- alongside profit and units sold for context.
-- Business insight: Identifies best-sellers to prioritize for
-- inventory, marketing spend, and supplier negotiations. Comparing
-- the sales rank to the profit rank also flags products that sell
-- well but earn comparatively little (candidates to re-price).
-- ------------------------------------------------------------
SELECT
    product,
    category,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    SUM(quantity)          AS units_sold
FROM sales
GROUP BY product, category
ORDER BY total_sales DESC
LIMIT 10;


-- ------------------------------------------------------------
-- 4. TOP CUSTOMERS BY TOTAL SPEND
-- ------------------------------------------------------------
-- What it does: Ranks customers by lifetime spend (a simple CLV proxy),
-- with order count and most recent purchase date.
-- Business insight: Surfaces your highest-value customers — the ones
-- worth prioritizing for loyalty perks, account management, or
-- personalized offers. A large gap between #1 and #10 signals revenue
-- concentration risk (over-reliance on a few accounts).
-- ------------------------------------------------------------
SELECT
    customer_id,
    customer_segment,
    ROUND(SUM(sales), 2)     AS total_spend,
    COUNT(DISTINCT order_id) AS total_orders,
    MAX(order_date)          AS last_order_date
FROM sales
GROUP BY customer_id, customer_segment
ORDER BY total_spend DESC
LIMIT 10;


-- ------------------------------------------------------------
-- 5. CATEGORY PERFORMANCE
-- ------------------------------------------------------------
-- What it does: Summarizes sales, profit, margin %, units, and order
-- count for each product category.
-- Business insight: Shows which categories drive revenue vs. which
-- drive profit — they're often not the same category. A high-revenue,
-- low-margin category (e.g. Electronics) may need pricing review, while
-- a low-revenue, high-margin category (e.g. Books) may be worth
-- promoting more heavily since each sale is more profitable.
-- ------------------------------------------------------------
SELECT
    category,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct,
    SUM(quantity)            AS units_sold,
    COUNT(DISTINCT order_id) AS orders
FROM sales
GROUP BY category
ORDER BY total_sales DESC;


-- ------------------------------------------------------------
-- 6. REGIONAL PERFORMANCE
-- ------------------------------------------------------------
-- What it does: Breaks down sales, profit, margin, customers, and
-- orders by region.
-- Business insight: Tells you where the business is strongest and
-- weakest geographically. If margins are similar across regions but
-- sales volume differs a lot (as here), the gap is about market size /
-- customer count, not pricing or cost efficiency — useful for deciding
-- where to invest in marketing or expansion.
-- ------------------------------------------------------------
SELECT
    region,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct,
    COUNT(DISTINCT customer_id) AS customers,
    COUNT(DISTINCT order_id)    AS orders
FROM sales
GROUP BY region
ORDER BY total_sales DESC;


-- ------------------------------------------------------------
-- 7. AVERAGE ORDER VALUE (AOV) — OVERALL AND BY SEGMENT
-- ------------------------------------------------------------
-- What it does: Divides total revenue by the number of distinct orders,
-- both company-wide and split by customer segment.
-- Business insight: AOV is a key lever for revenue growth — a small
-- increase (via bundling, upsells, free-shipping thresholds) multiplies
-- across every order. Comparing AOV by segment shows which customer
-- type is worth the most per transaction.
-- ------------------------------------------------------------
SELECT
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM sales;

SELECT
    customer_segment,
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
    COUNT(DISTINCT order_id) AS orders
FROM sales
GROUP BY customer_segment
ORDER BY avg_order_value DESC;


-- ------------------------------------------------------------
-- 8. REPEAT CUSTOMERS
-- ------------------------------------------------------------
-- What it does: Uses a CTE to count orders per customer, then
-- calculates what share of customers placed more than one order.
-- Business insight: Repeat purchase rate is a core loyalty/retention
-- metric. A high repeat rate means the business earns trust and repeat
-- revenue rather than depending entirely on constantly acquiring new
-- (expensive) customers.
-- ------------------------------------------------------------
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS order_count
    FROM sales
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2)
        AS repeat_customer_pct
FROM customer_orders;


-- ------------------------------------------------------------
-- 9. YEAR-OVER-YEAR (YoY) SALES GROWTH
-- ------------------------------------------------------------
-- What it does: Totals sales per calendar year, then uses the LAG()
-- window function to compare each year to the previous one and
-- calculate a % growth rate.
-- Business insight: The headline metric for "is the business growing?"
-- Essential for board reporting, forecasting, and spotting whether
-- growth is accelerating or stalling.
-- Note: LAG() is standard SQL, supported by PostgreSQL, MySQL 8+,
-- SQL Server, and SQLite 3.25+.
-- ------------------------------------------------------------
WITH yearly AS (
    SELECT
        strftime('%Y', order_date) AS order_year,
        SUM(sales) AS total_sales
    FROM sales
    GROUP BY order_year
)
SELECT
    order_year,
    ROUND(total_sales, 2) AS total_sales,
    ROUND(
        (total_sales - LAG(total_sales) OVER (ORDER BY order_year))
        * 100.0 / LAG(total_sales) OVER (ORDER BY order_year), 2
    ) AS yoy_growth_pct
FROM yearly
ORDER BY order_year;
