"""
create_database.py
--------------------
Builds a SQLite database from the cleaned e-commerce dataset.

Why SQLite: zero setup, single portable file, and standard SQL — the same
queries in business_queries.sql will run on PostgreSQL/MySQL with only
minor syntax tweaks (noted in comments where relevant).

Run:
    python create_database.py

Output:
    data/processed/ecommerce.db
"""

import sqlite3
import pandas as pd

CSV_PATH = "data/processed/ecommerce_sales_clean.csv"
DB_PATH = "data/processed/ecommerce.db"

# ------------------------------------------------------------------
# 1. LOAD CLEANED DATA
# ------------------------------------------------------------------
df = pd.read_csv(CSV_PATH, parse_dates=["Order Date", "Ship Date"])

# Keep only the core, analysis-ready columns for the SQL table
# (dropping helper/flag columns like Sales_Outlier keeps the schema clean —
# those live in the CSV for anyone who wants them)
core_cols = [
    "Order ID", "Customer ID", "Customer Segment", "Order Date", "Ship Date",
    "Ship Mode", "Product", "Category", "Region", "Quantity", "Price",
    "Discount", "Sales", "Profit"
]
df_sql = df[core_cols].copy()
df_sql["Order Date"] = df_sql["Order Date"].dt.strftime("%Y-%m-%d")
df_sql["Ship Date"] = df_sql["Ship Date"].dt.strftime("%Y-%m-%d")

# ------------------------------------------------------------------
# 2. CREATE DATABASE WITH AN EXPLICIT SCHEMA
# (rather than letting pandas infer types, we define them ourselves —
#  this is what you'd do against a real production database)
# ------------------------------------------------------------------
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS sales;

CREATE TABLE sales (
    order_id            TEXT NOT NULL,
    customer_id         TEXT NOT NULL,
    customer_segment    TEXT NOT NULL,
    order_date          DATE NOT NULL,
    ship_date           DATE NOT NULL,
    ship_mode           TEXT NOT NULL,
    product             TEXT NOT NULL,
    category            TEXT NOT NULL,
    region              TEXT NOT NULL,
    quantity            INTEGER NOT NULL,
    price               REAL NOT NULL,
    discount             REAL NOT NULL,
    sales               REAL NOT NULL,
    profit              REAL NOT NULL,
    PRIMARY KEY (order_id)
);

CREATE INDEX idx_sales_order_date ON sales(order_date);
CREATE INDEX idx_sales_customer_id ON sales(customer_id);
CREATE INDEX idx_sales_category ON sales(category);
CREATE INDEX idx_sales_region ON sales(region);
""")

# ------------------------------------------------------------------
# 3. LOAD DATA
# ------------------------------------------------------------------
df_sql.columns = [
    "order_id", "customer_id", "customer_segment", "order_date", "ship_date",
    "ship_mode", "product", "category", "region", "quantity", "price",
    "discount", "sales", "profit"
]
df_sql.to_sql("sales", conn, if_exists="append", index=False)

conn.commit()

# ------------------------------------------------------------------
# 4. QUICK VERIFICATION
# ------------------------------------------------------------------
row_count = cur.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
print(f"Database created at {DB_PATH}")
print(f"Rows loaded into 'sales' table: {row_count:,}")

cur.execute("SELECT * FROM sales LIMIT 3")
cols = [d[0] for d in cur.description]
print("\nColumns:", cols)
for row in cur.fetchall():
    print(row)

conn.close()
