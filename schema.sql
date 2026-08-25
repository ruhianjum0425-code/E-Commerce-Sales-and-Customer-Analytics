-- ============================================================
-- schema.sql
-- Table definition for the e-commerce sales dataset.
-- Written for SQLite; notes below show PostgreSQL/MySQL equivalents.
-- ============================================================

DROP TABLE IF EXISTS sales;

CREATE TABLE sales (
    order_id            TEXT NOT NULL,          -- PostgreSQL: VARCHAR(20)
    customer_id         TEXT NOT NULL,          -- PostgreSQL: VARCHAR(20)
    customer_segment    TEXT NOT NULL,          -- 'Consumer' | 'Corporate' | 'Small Business'
    order_date          DATE NOT NULL,
    ship_date           DATE NOT NULL,
    ship_mode           TEXT NOT NULL,          -- 'Standard' | 'Express' | 'Same-Day'
    product             TEXT NOT NULL,
    category            TEXT NOT NULL,
    region              TEXT NOT NULL,          -- 'North' | 'South' | 'East' | 'West' | 'Central'
    quantity            INTEGER NOT NULL,
    price               REAL NOT NULL,          -- PostgreSQL: NUMERIC(10,2)
    discount             REAL NOT NULL,          -- 0.0 to 1.0
    sales               REAL NOT NULL,          -- price * quantity * (1 - discount)
    profit               REAL NOT NULL,
    PRIMARY KEY (order_id)
);

-- Indexes to speed up the aggregate queries in business_queries.sql
CREATE INDEX idx_sales_order_date  ON sales(order_date);
CREATE INDEX idx_sales_customer_id ON sales(customer_id);
CREATE INDEX idx_sales_category    ON sales(category);
CREATE INDEX idx_sales_region      ON sales(region);

-- NOTE: In a real production system this would typically be normalized into
-- separate customers, products, and orders tables (3NF) with foreign keys.
-- A single wide table is used here deliberately — it's the common shape of
-- exported/flat sales data and keeps every query below a single-table query,
-- which is realistic for a reporting/analytics layer built on a data
-- warehouse extract.
