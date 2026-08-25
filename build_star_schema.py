"""
build_star_schema.py
----------------------
Transforms the flat cleaned dataset into a star schema optimized for
Power BI: one fact table + dimension tables (Date, Customer, Product,
Region). This is the standard, recommended data model for Power BI —
flat tables work but a star schema gives much faster DAX performance
and simpler relationships.

Run:
    python build_star_schema.py

Output (all in ../data/processed/powerbi/):
    fact_sales.csv
    dim_date.csv
    dim_customer.csv
    dim_product.csv
    dim_region.csv
"""

import pandas as pd
import numpy as np
import os

SRC_PATH = "data/processed/ecommerce_sales_clean.csv"
OUT_DIR = "data/processed/powerbi"
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(SRC_PATH, parse_dates=["Order Date", "Ship Date"])

# ------------------------------------------------------------------
# DIM_DATE — a proper date dimension is REQUIRED for Power BI time
# intelligence functions (TOTALYTD, SAMEPERIODLASTYEAR, DATEADD, etc.)
# It must span every date used anywhere in the model, continuously,
# with no gaps.
# ------------------------------------------------------------------
date_min = min(df["Order Date"].min(), df["Ship Date"].min())
date_max = max(df["Order Date"].max(), df["Ship Date"].max())

dim_date = pd.DataFrame({"Date": pd.date_range(date_min, date_max, freq="D")})
dim_date["DateKey"] = dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
dim_date["Year"] = dim_date["Date"].dt.year
dim_date["Quarter"] = "Q" + dim_date["Date"].dt.quarter.astype(str)
dim_date["Month"] = dim_date["Date"].dt.month
dim_date["MonthName"] = dim_date["Date"].dt.strftime("%B")
dim_date["MonthShort"] = dim_date["Date"].dt.strftime("%b")
dim_date["YearMonth"] = dim_date["Date"].dt.strftime("%Y-%m")
dim_date["Week"] = dim_date["Date"].dt.isocalendar().week
dim_date["DayOfWeek"] = dim_date["Date"].dt.day_name()
dim_date["DayOfWeekNum"] = dim_date["Date"].dt.weekday  # Monday=0, for correct sort order
dim_date["IsWeekend"] = dim_date["Date"].dt.weekday >= 5
dim_date = dim_date[[
    "DateKey", "Date", "Year", "Quarter", "Month", "MonthName", "MonthShort",
    "YearMonth", "Week", "DayOfWeek", "DayOfWeekNum", "IsWeekend"
]]
dim_date.to_csv(f"{OUT_DIR}/dim_date.csv", index=False)

# ------------------------------------------------------------------
# DIM_CUSTOMER
# ------------------------------------------------------------------
dim_customer = (
    df.groupby("Customer ID")
    .agg(CustomerSegment=("Customer Segment", "first"),
         Region=("Region", "first"),
         FirstOrderDate=("Order Date", "min"),
         LastOrderDate=("Order Date", "max"))
    .reset_index()
    .rename(columns={"Customer ID": "CustomerID"})
)
dim_customer.to_csv(f"{OUT_DIR}/dim_customer.csv", index=False)

# ------------------------------------------------------------------
# DIM_PRODUCT
# ------------------------------------------------------------------
dim_product = (
    df.groupby(["Product", "Category"])
    .agg(AvgPrice=("Price", "mean"))
    .reset_index()
)
dim_product["AvgPrice"] = dim_product["AvgPrice"].round(2)
dim_product.insert(0, "ProductID", range(1, len(dim_product) + 1))
dim_product.to_csv(f"{OUT_DIR}/dim_product.csv", index=False)

# ------------------------------------------------------------------
# DIM_REGION
# ------------------------------------------------------------------
dim_region = pd.DataFrame({"Region": sorted(df["Region"].unique())})
dim_region.insert(0, "RegionID", range(1, len(dim_region) + 1))
dim_region.to_csv(f"{OUT_DIR}/dim_region.csv", index=False)

# ------------------------------------------------------------------
# FACT_SALES — grain: one row per order line. Foreign keys only,
# no descriptive attributes (those live in the dimension tables).
# ------------------------------------------------------------------
product_key = dim_product.set_index(["Product", "Category"])["ProductID"]

fact = df.copy()
fact["DateKey"] = fact["Order Date"].dt.strftime("%Y%m%d").astype(int)
fact["ShipDateKey"] = fact["Ship Date"].dt.strftime("%Y%m%d").astype(int)
fact["ProductID"] = fact.set_index(["Product", "Category"]).index.map(product_key).values
fact = fact.rename(columns={"Customer ID": "CustomerID", "Region": "Region"})

fact_sales = fact[[
    "Order ID", "CustomerID", "ProductID", "Region", "DateKey", "ShipDateKey",
    "Ship Mode", "Quantity", "Price", "Discount", "Sales", "Profit"
]].rename(columns={
    "Order ID": "OrderID", "Ship Mode": "ShipMode"
})
fact_sales.to_csv(f"{OUT_DIR}/fact_sales.csv", index=False)

print("Star schema created in", OUT_DIR)
for name, tbl in [("fact_sales", fact_sales), ("dim_date", dim_date),
                   ("dim_customer", dim_customer), ("dim_product", dim_product),
                   ("dim_region", dim_region)]:
    print(f"  {name:15s} {tbl.shape[0]:>6,} rows x {tbl.shape[1]} cols")
