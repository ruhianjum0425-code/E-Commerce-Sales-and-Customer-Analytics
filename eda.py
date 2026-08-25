"""
eda.py
-------
Exploratory Data Analysis for the cleaned e-commerce dataset.
Covers: overall KPIs, time trends, category/product performance,
region performance, customer analysis, discount impact, and outlier review.

Run:
    python eda.py

Output:
    Console summary tables + PNG charts saved to ../reports/figures/
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110

DATA_PATH = "data/processed/ecommerce_sales_clean.csv"
FIG_DIR = "reports/figures"

df = pd.read_csv(DATA_PATH, parse_dates=["Order Date", "Ship Date"])

# ============================================================
# 1. OVERALL KPIs
# ============================================================
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = df["Order ID"].nunique()
total_customers = df["Customer ID"].nunique()
total_units = df["Quantity"].sum()
avg_order_value = total_sales / total_orders
overall_margin = total_profit / total_sales * 100

print("=" * 60)
print("1. OVERALL KPIs")
print("=" * 60)
print(f"Total Sales:            ${total_sales:,.2f}")
print(f"Total Profit:           ${total_profit:,.2f}")
print(f"Overall Profit Margin:  {overall_margin:.1f}%")
print(f"Total Orders:           {total_orders:,}")
print(f"Total Units Sold:       {total_units:,}")
print(f"Unique Customers:       {total_customers:,}")
print(f"Avg Order Value (AOV):  ${avg_order_value:,.2f}")

# ============================================================
# 2. TIME TRENDS (Monthly Sales & Profit)
# ============================================================
monthly = df.groupby("Order Month").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique")
).reset_index().sort_values("Order Month")

print("\n" + "=" * 60)
print("2. MONTHLY TREND (first 5 rows)")
print("=" * 60)
print(monthly.head())

fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.plot(monthly["Order Month"], monthly["Sales"], marker="o", color="#2563eb", label="Sales")
ax1.plot(monthly["Order Month"], monthly["Profit"], marker="o", color="#16a34a", label="Profit")
ax1.set_title("Monthly Sales & Profit Trend (2023–2024)", fontsize=13, fontweight="bold")
ax1.set_xlabel("Month")
ax1.set_ylabel("Amount ($)")
ax1.legend()
plt.xticks(rotation=90, fontsize=7)
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/01_monthly_sales_profit_trend.png")
plt.close()

# Day-of-week pattern
dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
dow = df.groupby("Order Day Of Week")["Sales"].sum().reindex(dow_order)

plt.figure(figsize=(9, 5))
sns.barplot(x=dow.index, y=dow.values, color="#2563eb")
plt.title("Total Sales by Day of Week", fontsize=13, fontweight="bold")
plt.ylabel("Sales ($)")
plt.xlabel("")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/02_sales_by_day_of_week.png")
plt.close()

# ============================================================
# 3. CATEGORY PERFORMANCE
# ============================================================
category_perf = df.groupby("Category").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Units=("Quantity", "sum"),
    Orders=("Order ID", "nunique")
).sort_values("Sales", ascending=False)
category_perf["Margin %"] = (category_perf["Profit"] / category_perf["Sales"] * 100).round(1)

print("\n" + "=" * 60)
print("3. CATEGORY PERFORMANCE")
print("=" * 60)
print(category_perf)

plt.figure(figsize=(10, 5))
sns.barplot(x=category_perf["Sales"], y=category_perf.index, color="#2563eb")
plt.title("Total Sales by Category", fontsize=13, fontweight="bold")
plt.xlabel("Sales ($)")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/03_sales_by_category.png")
plt.close()

plt.figure(figsize=(10, 5))
sns.barplot(x=category_perf["Margin %"], y=category_perf.index, color="#16a34a")
plt.title("Profit Margin % by Category", fontsize=13, fontweight="bold")
plt.xlabel("Profit Margin (%)")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/04_margin_by_category.png")
plt.close()

# ============================================================
# 4. TOP / BOTTOM PRODUCTS
# ============================================================
product_perf = df.groupby("Product").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Units=("Quantity", "sum")
).sort_values("Sales", ascending=False)

top10_products = product_perf.head(10)
bottom5_products = product_perf.tail(5)

print("\n" + "=" * 60)
print("4. TOP 10 PRODUCTS BY SALES")
print("=" * 60)
print(top10_products)
print("\nBOTTOM 5 PRODUCTS BY SALES")
print(bottom5_products)

plt.figure(figsize=(10, 6))
sns.barplot(x=top10_products["Sales"], y=top10_products.index, color="#f97316")
plt.title("Top 10 Products by Sales", fontsize=13, fontweight="bold")
plt.xlabel("Sales ($)")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/05_top10_products.png")
plt.close()

# ============================================================
# 5. REGION PERFORMANCE
# ============================================================
region_perf = df.groupby("Region").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Orders=("Order ID", "nunique"),
    Customers=("Customer ID", "nunique")
).sort_values("Sales", ascending=False)
region_perf["Margin %"] = (region_perf["Profit"] / region_perf["Sales"] * 100).round(1)

print("\n" + "=" * 60)
print("5. REGION PERFORMANCE")
print("=" * 60)
print(region_perf)

plt.figure(figsize=(9, 5))
sns.barplot(x=region_perf.index, y=region_perf["Sales"], color="#2563eb")
plt.title("Total Sales by Region", fontsize=13, fontweight="bold")
plt.ylabel("Sales ($)")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/06_sales_by_region.png")
plt.close()

# ============================================================
# 6. CUSTOMER SEGMENT ANALYSIS
# ============================================================
segment_perf = df.groupby("Customer Segment").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum"),
    Customers=("Customer ID", "nunique"),
    Orders=("Order ID", "nunique")
).sort_values("Sales", ascending=False)
segment_perf["AOV"] = (segment_perf["Sales"] / segment_perf["Orders"]).round(2)

print("\n" + "=" * 60)
print("6. CUSTOMER SEGMENT PERFORMANCE")
print("=" * 60)
print(segment_perf)

# Top 10 customers by total spend (CLV proxy)
customer_value = df.groupby("Customer ID").agg(
    Total_Spend=("Sales", "sum"),
    Orders=("Order ID", "nunique"),
    Last_Order=("Order Date", "max")
).sort_values("Total_Spend", ascending=False)

print("\nTOP 10 CUSTOMERS BY TOTAL SPEND")
print(customer_value.head(10))

# Pareto check: what % of customers drive 80% of sales?
customer_value_sorted = customer_value.sort_values("Total_Spend", ascending=False)
customer_value_sorted["cum_pct_sales"] = customer_value_sorted["Total_Spend"].cumsum() / customer_value_sorted["Total_Spend"].sum()
n_for_80pct = (customer_value_sorted["cum_pct_sales"] <= 0.80).sum() + 1
pct_customers_for_80pct = n_for_80pct / len(customer_value_sorted) * 100
print(f"\n{pct_customers_for_80pct:.1f}% of customers generate 80% of total sales "
      f"({n_for_80pct:,} of {len(customer_value_sorted):,} customers)")

plt.figure(figsize=(8, 5))
sns.barplot(x=segment_perf.index, y=segment_perf["Sales"], color="#2563eb")
plt.title("Total Sales by Customer Segment", fontsize=13, fontweight="bold")
plt.ylabel("Sales ($)")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/07_sales_by_segment.png")
plt.close()

# ============================================================
# 7. DISCOUNT vs PROFIT MARGIN
# ============================================================
df["Discount Bucket"] = pd.cut(
    df["Discount"], bins=[-0.01, 0, 0.1, 0.2, 0.3, 1.0],
    labels=["0%", "1-10%", "11-20%", "21-30%", "30%+"]
)
discount_impact = df.groupby("Discount Bucket", observed=True).agg(
    Avg_Margin=("Gross Margin %", "mean"),
    Orders=("Order ID", "nunique"),
    Sales=("Sales", "sum")
)
discount_impact["Avg_Margin"] = (discount_impact["Avg_Margin"] * 100).round(1)

print("\n" + "=" * 60)
print("7. DISCOUNT LEVEL vs AVERAGE PROFIT MARGIN")
print("=" * 60)
print(discount_impact)

plt.figure(figsize=(8, 5))
sns.barplot(x=discount_impact.index, y=discount_impact["Avg_Margin"], color="#dc2626")
plt.title("Average Profit Margin % by Discount Level", fontsize=13, fontweight="bold")
plt.ylabel("Avg Profit Margin (%)")
plt.xlabel("Discount Applied")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/08_discount_vs_margin.png")
plt.close()

# ============================================================
# 8. DISTRIBUTIONS & OUTLIERS
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
sns.histplot(df["Sales"], bins=50, ax=axes[0], color="#2563eb")
axes[0].set_title("Distribution of Sales per Order Line")
sns.boxplot(x=df["Sales"], ax=axes[1], color="#2563eb")
axes[1].set_title("Sales Outliers (Box Plot)")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/09_sales_distribution_outliers.png")
plt.close()

print("\n" + "=" * 60)
print("8. OUTLIER SUMMARY (flagged during cleaning)")
print("=" * 60)
print(f"Sales outliers flagged:   {df['Sales_Outlier'].sum():,} rows "
      f"({df['Sales_Outlier'].mean()*100:.1f}% of data)")
print(f"Profit outliers flagged:  {df['Profit_Outlier'].sum():,} rows "
      f"({df['Profit_Outlier'].mean()*100:.1f}% of data)")

# ============================================================
# 9. CORRELATION HEATMAP
# ============================================================
numeric_cols = ["Quantity", "Price", "Discount", "Sales", "Profit", "Fulfillment Days"]
corr = df[numeric_cols].corr()

plt.figure(figsize=(7, 6))
sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, fmt=".2f")
plt.title("Correlation Between Key Numeric Variables", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{FIG_DIR}/10_correlation_heatmap.png")
plt.close()

print("\nAll charts saved to:", FIG_DIR)
print("EDA complete.")
