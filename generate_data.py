"""
generate_data.py
-----------------
Generates a realistic, internally-consistent E-Commerce Sales & Customer
Analytics dataset for portfolio / practice purposes.

Run:
    python generate_data.py

Output:
    ../data/raw/ecommerce_sales.csv
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# ------------------------------------------------------------------
# 0. CONFIG
# ------------------------------------------------------------------
SEED = 42
N_ORDERS = 12000            # number of order lines (rows)
N_CUSTOMERS = 2500
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)

rng = np.random.default_rng(SEED)

# ------------------------------------------------------------------
# 1. REFERENCE / LOOKUP DATA
# ------------------------------------------------------------------
# Category -> list of (product name, base unit price, base cost ratio)
CATALOG = {
    "Electronics": [
        ("Wireless Mouse", 25, 0.55), ("Bluetooth Speaker", 60, 0.50),
        ("USB-C Charger", 20, 0.45), ("Laptop Stand", 35, 0.40),
        ("Noise Cancelling Headphones", 150, 0.55), ("Smartwatch", 200, 0.50),
        ("Webcam HD", 45, 0.45), ("Portable SSD 1TB", 90, 0.60),
    ],
    "Clothing": [
        ("Men's T-Shirt", 18, 0.35), ("Women's Jeans", 45, 0.40),
        ("Winter Jacket", 90, 0.45), ("Running Shoes", 70, 0.45),
        ("Wool Sweater", 55, 0.40), ("Baseball Cap", 15, 0.30),
    ],
    "Home & Kitchen": [
        ("Non-stick Pan Set", 65, 0.45), ("Electric Kettle", 35, 0.40),
        ("Blender", 55, 0.45), ("Bedsheet Set", 40, 0.35),
        ("LED Desk Lamp", 28, 0.35), ("Vacuum Cleaner", 120, 0.50),
    ],
    "Beauty & Personal Care": [
        ("Face Moisturizer", 22, 0.30), ("Electric Toothbrush", 40, 0.40),
        ("Hair Dryer", 38, 0.40), ("Perfume 50ml", 65, 0.35),
        ("Makeup Kit", 48, 0.35),
    ],
    "Sports & Outdoors": [
        ("Yoga Mat", 25, 0.35), ("Dumbbell Set 10kg", 55, 0.45),
        ("Camping Tent 2P", 110, 0.50), ("Cycling Helmet", 40, 0.40),
        ("Water Bottle 1L", 12, 0.30),
    ],
    "Books & Stationery": [
        ("Notebook Pack (3)", 10, 0.30), ("Fiction Novel", 15, 0.35),
        ("Desk Organizer", 20, 0.35), ("Fountain Pen", 18, 0.30),
    ],
    "Toys & Games": [
        ("Building Blocks Set", 35, 0.40), ("Board Game", 30, 0.40),
        ("Remote Control Car", 45, 0.45), ("Puzzle 1000pc", 18, 0.35),
    ],
}
ALL_CATEGORIES = list(CATALOG.keys())
CATEGORY_WEIGHTS = np.array([0.24, 0.18, 0.17, 0.13, 0.12, 0.08, 0.08])
CATEGORY_WEIGHTS = CATEGORY_WEIGHTS / CATEGORY_WEIGHTS.sum()

REGIONS = ["North", "South", "East", "West", "Central"]
REGION_WEIGHTS = [0.24, 0.22, 0.20, 0.20, 0.14]

SEGMENTS = ["Consumer", "Corporate", "Small Business"]
SEGMENT_WEIGHTS = [0.55, 0.25, 0.20]

SHIP_MODES = ["Standard", "Express", "Same-Day"]
SHIP_WEIGHTS = [0.65, 0.28, 0.07]

# ------------------------------------------------------------------
# 2. CUSTOMER MASTER TABLE
# (each customer has a fixed segment & region -> realistic repeat behavior)
# ------------------------------------------------------------------
customer_ids = [f"CUST-{i:05d}" for i in range(1, N_CUSTOMERS + 1)]
customer_segment_map = dict(zip(
    customer_ids, rng.choice(SEGMENTS, size=N_CUSTOMERS, p=SEGMENT_WEIGHTS)
))
customer_region_map = dict(zip(
    customer_ids, rng.choice(REGIONS, size=N_CUSTOMERS, p=REGION_WEIGHTS)
))
# some customers are far more active than others (Pareto-ish behavior)
customer_activity_weight = rng.pareto(a=2.0, size=N_CUSTOMERS) + 0.1
customer_activity_weight = customer_activity_weight / customer_activity_weight.sum()

# ------------------------------------------------------------------
# 3. GENERATE ORDER LINES
# ------------------------------------------------------------------
def random_dates(start, end, n):
    delta_days = (end - start).days
    # slight seasonality boost for Nov/Dec (holiday shopping)
    offsets = rng.integers(0, delta_days, size=n)
    dates = [start + timedelta(days=int(o)) for o in offsets]
    return dates

order_customer = rng.choice(customer_ids, size=N_ORDERS, p=customer_activity_weight)
order_dates = random_dates(START_DATE, END_DATE, N_ORDERS)
order_categories = rng.choice(ALL_CATEGORIES, size=N_ORDERS, p=CATEGORY_WEIGHTS)

rows = []
for i in range(N_ORDERS):
    cust_id = order_customer[i]
    category = order_categories[i]
    product, base_price, cost_ratio = CATALOG[category][
        rng.integers(0, len(CATALOG[category]))
    ]

    # price with small random variation (promotions / regional pricing)
    price = round(base_price * rng.uniform(0.92, 1.08), 2)
    quantity = int(rng.choice([1, 2, 3, 4, 5], p=[0.45, 0.25, 0.15, 0.10, 0.05]))

    # discount: most orders have small/no discount, occasional deep promo
    discount = float(rng.choice(
        [0.0, 0.05, 0.10, 0.15, 0.20, 0.30],
        p=[0.35, 0.20, 0.20, 0.13, 0.08, 0.04]
    ))

    gross_sales = price * quantity
    sales = round(gross_sales * (1 - discount), 2)
    cost = round(gross_sales * cost_ratio, 2)
    profit = round(sales - cost, 2)

    order_date = order_dates[i]
    ship_mode = rng.choice(SHIP_MODES, p=SHIP_WEIGHTS)
    ship_days = {"Standard": rng.integers(3, 7),
                 "Express": rng.integers(1, 3),
                 "Same-Day": 0}[ship_mode]
    ship_date = order_date + timedelta(days=int(ship_days))

    rows.append({
        "Order ID": f"ORD-{100000 + i}",
        "Customer ID": cust_id,
        "Customer Segment": customer_segment_map[cust_id],
        "Order Date": order_date.strftime("%Y-%m-%d"),
        "Ship Date": ship_date.strftime("%Y-%m-%d"),
        "Ship Mode": ship_mode,
        "Product": product,
        "Category": category,
        "Region": customer_region_map[cust_id],
        "Quantity": quantity,
        "Price": price,
        "Discount": discount,
        "Sales": sales,
        "Profit": profit,
    })

df = pd.DataFrame(rows)

# ------------------------------------------------------------------
# 4. INJECT REALISTIC "DIRTY DATA" (optional but great for a portfolio —
#    shows you can handle real-world messiness during cleaning)
# ------------------------------------------------------------------
dirty_idx = rng.choice(df.index, size=int(0.02 * len(df)), replace=False)
for idx in dirty_idx:
    choice = rng.integers(0, 3)
    if choice == 0:
        df.loc[idx, "Discount"] = np.nan          # missing discount
    elif choice == 1:
        df.loc[idx, "Region"] = df.loc[idx, "Region"].lower()  # inconsistent casing
    else:
        df.loc[idx, "Quantity"] = -abs(df.loc[idx, "Quantity"])  # bad data entry

# a handful of full duplicate rows (common in real exports)
dupe_rows = df.sample(n=15, random_state=SEED)
df = pd.concat([df, dupe_rows], ignore_index=True)

# ------------------------------------------------------------------
# 5. SAVE
# ------------------------------------------------------------------
df = df.sort_values("Order Date").reset_index(drop=True)
output_path = "../data/raw/ecommerce_sales.csv"
df.to_csv(output_path, index=False)

print(f"Generated {len(df):,} rows -> {output_path}")
print(df.head())
