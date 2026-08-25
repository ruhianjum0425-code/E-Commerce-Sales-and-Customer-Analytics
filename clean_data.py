"""
clean_data.py
--------------
Complete data cleaning & preprocessing pipeline for the e-commerce dataset.

Handles:
    1. Incorrect data types (dates, numerics)
    2. Missing values
    3. Duplicate records
    4. Inconsistent categorical values (casing, whitespace)
    5. Invalid values (negative quantities, negative prices)
    6. Outliers (IQR method, flagged not deleted)
    7. Feature engineering for EDA

Run:
    python clean_data.py

Output:
    data/processed/ecommerce_sales_clean.csv
    Console: a full cleaning report
"""

import pandas as pd
import numpy as np

RAW_PATH = "data/raw/ecommerce_sales.csv"
OUT_PATH = "data/processed/ecommerce_sales_clean.csv"

pd.set_option("display.width", 120)


def load_data(path: str) -> pd.DataFrame:
    """Load raw CSV. Dates are parsed AFTER cleaning, since raw dates can
    sometimes be malformed in real-world exports — safer to inspect first."""
    df = pd.read_csv(path)
    return df


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    report = {}
    report["rows_before"] = len(df)

    # ------------------------------------------------------------
    # 1. FIX DATA TYPES
    # ------------------------------------------------------------
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], errors="coerce")
    bad_dates = df["Order Date"].isna().sum()
    report["unparseable_dates"] = int(bad_dates)
    df = df.dropna(subset=["Order Date"])  # can't analyze a row with no date

    for col in ["Quantity", "Price", "Discount", "Sales", "Profit"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # ------------------------------------------------------------
    # 2. REMOVE DUPLICATE RECORDS
    # ------------------------------------------------------------
    before = len(df)
    df = df.drop_duplicates()
    report["exact_duplicates_removed"] = before - len(df)

    # also check duplicate Order IDs pointing to different data (data integrity issue)
    dup_order_ids = df["Order ID"].duplicated().sum()
    report["duplicate_order_ids_remaining"] = int(dup_order_ids)

    # ------------------------------------------------------------
    # 3. STANDARDIZE INCONSISTENT CATEGORICAL VALUES
    # ------------------------------------------------------------
    text_cols = ["Region", "Category", "Product", "Customer Segment", "Ship Mode"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip().str.title()

    # ------------------------------------------------------------
    # 4. HANDLE MISSING VALUES
    # ------------------------------------------------------------
    missing_before = df.isna().sum()

    # Discount: missing -> assume no discount was applied (0%)
    df["Discount"] = df["Discount"].fillna(0.0)

    # Any remaining missing numeric values -> fill with column median
    # (median is robust to outliers, unlike mean)
    for col in ["Quantity", "Price", "Sales", "Profit"]:
        n_missing = df[col].isna().sum()
        if n_missing > 0:
            df[col] = df[col].fillna(df[col].median())

    missing_after = df.isna().sum()
    report["missing_values_before"] = missing_before[missing_before > 0].to_dict()
    report["missing_values_after"] = missing_after[missing_after > 0].to_dict()

    # ------------------------------------------------------------
    # 5. FIX INVALID VALUES
    # ------------------------------------------------------------
    # Negative quantities are a data-entry error -> convert to positive
    invalid_qty = (df["Quantity"] < 0).sum()
    df["Quantity"] = df["Quantity"].abs()
    report["negative_quantities_fixed"] = int(invalid_qty)

    # Quantity of 0 doesn't make sense for a completed order -> drop
    zero_qty = (df["Quantity"] == 0).sum()
    df = df[df["Quantity"] > 0]
    report["zero_quantity_rows_dropped"] = int(zero_qty)

    # Negative prices/sales are invalid -> drop (can't sell for negative money)
    before = len(df)
    df = df[(df["Price"] > 0) & (df["Sales"] >= 0)]
    report["invalid_price_or_sales_dropped"] = before - len(df)

    # Discount must be between 0 and 1 (0%-100%)
    before = len(df)
    df = df[(df["Discount"] >= 0) & (df["Discount"] <= 1)]
    report["invalid_discount_dropped"] = before - len(df)

    # Ship Date earlier than Order Date is impossible -> fix by swapping/nulling
    bad_ship = df["Ship Date"] < df["Order Date"]
    report["ship_before_order_fixed"] = int(bad_ship.sum())
    df.loc[bad_ship, "Ship Date"] = df.loc[bad_ship, "Order Date"]

    # ------------------------------------------------------------
    # 6. RECALCULATE SALES TO ENSURE INTERNAL CONSISTENCY
    # (flag rows where recorded Sales doesn't match Price*Qty*(1-Discount))
    # ------------------------------------------------------------
    expected_sales = (df["Price"] * df["Quantity"] * (1 - df["Discount"])).round(2)
    mismatch = (df["Sales"] - expected_sales).abs() > 0.01
    report["sales_formula_mismatches_flagged"] = int(mismatch.sum())
    df["Sales_Recalc_Flag"] = mismatch

    # ------------------------------------------------------------
    # 7. OUTLIER DETECTION (IQR method) — FLAG, DON'T BLINDLY DELETE
    # Deleting outliers in sales data can remove real bulk/VIP orders,
    # so we flag them for the analyst to review rather than dropping.
    # ------------------------------------------------------------
    def iqr_bounds(series, k=1.5):
        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        return q1 - k * iqr, q3 + k * iqr

    for col in ["Sales", "Profit", "Quantity"]:
        lower, upper = iqr_bounds(df[col])
        flag_col = f"{col}_Outlier"
        df[flag_col] = (df[col] < lower) | (df[col] > upper)
        report[f"{col.lower()}_outliers_flagged"] = int(df[flag_col].sum())

    # ------------------------------------------------------------
    # 8. FEATURE ENGINEERING (useful fields for EDA)
    # ------------------------------------------------------------
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Order Quarter"] = df["Order Date"].dt.to_period("Q").astype(str)
    df["Order Day Of Week"] = df["Order Date"].dt.day_name()
    df["Fulfillment Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["Gross Margin %"] = (df["Profit"] / df["Sales"]).replace([np.inf, -np.inf], 0).round(4)

    report["rows_after"] = len(df)
    return df.reset_index(drop=True), report


def print_report(report: dict):
    print("=" * 60)
    print("DATA CLEANING REPORT")
    print("=" * 60)
    for k, v in report.items():
        print(f"{k:38s}: {v}")
    print("=" * 60)


if __name__ == "__main__":
    df_raw = load_data(RAW_PATH)
    df_clean, report = clean(df_raw)
    df_clean.to_csv(OUT_PATH, index=False)
    print_report(report)
    print(f"\nSaved cleaned dataset -> {OUT_PATH}  ({len(df_clean):,} rows, {df_clean.shape[1]} columns)")
