# Power BI Dashboard — E-Commerce Sales & Customer Analytics

A 5-page dashboard design built on the star schema in `data/processed/powerbi/`
and the measures in `dax_measures.dax`. This document covers the data model,
every page's layout, which visual to use for each chart, all slicers/filters,
and a step-by-step build sequence.

---

## 1. Data Model

Import these 5 files from `data/processed/powerbi/` into Power BI (**Get Data
→ Text/CSV**, once per file):

| Table | Role | Key |
|---|---|---|
| `fact_sales.csv` | Fact table — one row per order line | `OrderID` |
| `dim_date.csv` | Date dimension | `DateKey` |
| `dim_customer.csv` | Customer dimension | `CustomerID` |
| `dim_product.csv` | Product dimension | `ProductID` |
| `dim_region.csv` | Region dimension | `RegionID` (optional — `Region` text also lives directly on Fact_Sales for a simpler single-hop relationship) |

**Relationships** (all 1-to-many, single direction, from dimension → fact):
- `Dim_Date[DateKey]` → `Fact_Sales[DateKey]`
- `Dim_Customer[CustomerID]` → `Fact_Sales[CustomerID]`
- `Dim_Product[ProductID]` → `Fact_Sales[ProductID]`

**Why a star schema instead of one flat table:** faster DAX aggregations,
smaller model size (repeated text like product/category names is stored once
in the dimension, not on every fact row), and it unlocks proper time
intelligence (`TOTALYTD`, `SAMEPERIODLASTYEAR`) which requires a dedicated,
continuous date table.

**Critical setup step:** After loading, go to **Modeling → Mark as Date
Table** on `Dim_Date`, using the `Date` column. Every time-intelligence
measure in `dax_measures.dax` depends on this.

---

## 2. KPIs (used across every page as Card visuals)

| KPI | Measure | Why it matters |
|---|---|---|
| Total Sales | `[Total Sales]` | Top-line revenue |
| Total Profit | `[Total Profit]` | Bottom-line health |
| Profit Margin % | `[Profit Margin %]` | Efficiency, not just size |
| Total Orders | `[Total Orders]` | Volume of transactions |
| Total Customers | `[Total Customers]` | Size of the customer base |
| Average Order Value | `[Average Order Value]` | Revenue per transaction |
| YoY Sales Growth | `[Sales YoY %]` | Is the business growing? |
| Repeat Customer Rate | `[Repeat Customer Rate %]` | Loyalty/retention signal |

---

## 3. Dashboard Pages

### Page 1 — Executive Overview
The page a manager opens first — everything that matters, at a glance.

| Visual | Type | Fields |
|---|---|---|
| Total Sales, Total Profit, Total Orders, AOV | 4 Card visuals | one measure each |
| Monthly Sales & Profit Trend | Line chart | Axis: `Dim_Date[YearMonth]`, Values: `[Total Sales]`, `[Total Profit]` |
| Sales by Category | Bar chart (horizontal) | Axis: `Dim_Product[Category]`, Values: `[Total Sales]` |
| Sales by Region | Map or column chart | `Fact_Sales[Region]`, `[Total Sales]` |
| YoY Growth | Card with `[Sales YoY %]`, conditional formatting (green if positive, red if negative) |

**Layout:** KPI cards in a row across the top; trend line spans the full
width beneath; category bar chart and region chart side-by-side at the
bottom.

---

### Page 2 — Product Performance
| Visual | Type | Fields |
|---|---|---|
| Top 10 Products by Sales | Bar chart, sorted descending, filtered Top N | Axis: `Dim_Product[Product]`, Values: `[Total Sales]` |
| Product Profit vs Sales | Scatter chart | X: `[Total Sales]`, Y: `[Total Profit]`, Size: `[Total Units Sold]`, Legend: `Category` |
| Category Profit Margin % | Bar chart | Axis: `Category`, Values: `[Profit Margin %]` |
| Product Detail Table | Table visual | Product, Category, Sales, Profit, Units, `[Product Sales Rank]` |

**Insight this page enables:** which products drive volume vs. which drive
margin — the scatter chart makes outliers (high sales, low profit) visually
obvious in a way a table can't.

---

### Page 3 — Customer Analysis
| Visual | Type | Fields |
|---|---|---|
| Total Customers, Repeat Rate, AOV, CLV | 4 Cards | measures |
| Top 10 Customers by Spend | Bar chart | Axis: `Dim_Customer[CustomerID]`, Values: `[Total Sales]` |
| Sales by Customer Segment | Donut chart | Legend: `Dim_Customer[CustomerSegment]`, Values: `[Total Sales]` |
| New vs Repeat Customers Over Time | Stacked column chart | Axis: `YearMonth`, Values: `[New Customers]`, computed repeat count |
| Customer Detail Table | Table with conditional formatting | CustomerID, Segment, Total Spend, Orders, Last Order Date |

**Insight this page enables:** who the highest-value customers are, whether
the business depends on repeat buyers or constant new acquisition, and which
segment (Consumer/Corporate/Small Business) is most valuable per order.

---

### Page 4 — Category & Regional Analysis
| Visual | Type | Fields |
|---|---|---|
| Sales & Profit by Category | Clustered bar chart | Axis: `Category`, Values: `[Total Sales]`, `[Total Profit]` |
| Category Treemap | Treemap | Group: `Category`, Values: `[Total Sales]` — size shows relative scale at a glance |
| Regional Sales Map | Filled map or bubble map | Location: `Region`, Size: `[Total Sales]` |
| Region x Category Matrix | Matrix visual | Rows: `Region`, Columns: `Category`, Values: `[Total Sales]` — heatmap conditional formatting |

**Insight this page enables:** the matrix + heatmap combination is the
fastest way to spot a specific region/category combination that's
under-performing, which a simple bar chart would hide.

---

### Page 5 — Monthly Trends & Time Analysis
| Visual | Type | Fields |
|---|---|---|
| Sales Trend with YoY comparison | Line chart, dual series | `[Total Sales]` current year vs `[Sales LY]` |
| MTD / YTD Cards | Cards | `[Sales MTD]`, `[Sales YTD]` |
| Sales by Day of Week | Column chart | Axis: `Dim_Date[DayOfWeek]` (sorted by `DayOfWeekNum`), Values: `[Total Sales]` |
| Rolling 3-Month Trend | Line chart | `[Rolling 3-Month Sales]` — smooths noise to show the underlying trend |
| Discount Level vs Margin | Column chart | Axis: discount bucket (build a calculated column or grouping on `Discount`), Values: `[Profit Margin %]` |

**Insight this page enables:** separates genuine trend from month-to-month
noise, and directly answers "is discounting hurting our margin?"

---

## 4. Slicers & Filters

Place these on every page (or use a **Sync Slicers** setup so one selection
applies dashboard-wide):

| Slicer | Field | Type |
|---|---|---|
| Date Range | `Dim_Date[Date]` | Between (date range slicer) |
| Region | `Fact_Sales[Region]` | List / dropdown |
| Category | `Dim_Product[Category]` | List |
| Customer Segment | `Dim_Customer[CustomerSegment]` | List |
| Ship Mode | `Fact_Sales[ShipMode]` | Dropdown |

**How to sync slicers across pages:** View ribbon → Sync slicers → check
the pages you want each slicer to affect. This lets someone filter to
"Q4 2024, Electronics only" once and have it apply to every page.

**Page-level filters** (set in the Filters pane, not visible as slicers):
- Top N filters on the "Top 10 Products" and "Top 10 Customers" visuals
  (Filter type: Top N, by `[Total Sales]`)

---

## 5. Step-by-Step Build Instructions

1. **Get the data.** Run `scripts/build_star_schema.py` to generate the 5
   CSVs, then in Power BI Desktop: **Home → Get Data → Text/CSV** and load
   each of the 5 files.

2. **Build the relationships.** Go to **Model view**. Drag `DateKey` from
   `Dim_Date` onto `DateKey` in `Fact_Sales`; repeat for `CustomerID` and
   `ProductID`. Confirm each relationship shows a "1" on the dimension side
   and "*" (many) on the fact side.

3. **Mark the date table.** Select `Dim_Date` → **Modeling → Mark as Date
   Table** → choose the `Date` column.

4. **Create the measures table.** **Modeling → New Table**, type
   `_Measures = ROW("temp", 0)`, then delete the temp column via the
   Table Tools ribbon so it's a clean empty table. Add every measure from
   `dax_measures.dax` here via **Modeling → New Measure**.

5. **Format each measure.** Select each measure in the Fields pane → Measure
   tools ribbon → set format (currency, percentage, or whole number per the
   notes at the bottom of `dax_measures.dax`).

6. **Build Page 1 (Executive Overview) first.** Add 4 Card visuals for the
   headline KPIs, then the monthly trend line chart, then the category and
   region charts. Get this page right before moving to the others — it sets
   the visual style (colors, fonts, card formatting) the rest of the report
   will reuse.

7. **Duplicate the page style.** Right-click Page 1's tab → Duplicate Page,
   then swap out the visuals for Page 2's content. This keeps formatting
   consistent without rebuilding from scratch each time.

8. **Build Pages 2–5** following the visual tables above.

9. **Add slicers.** On each page, add the 5 slicers listed in section 4.
   Format them consistently (same font, same position) so the report feels
   like one cohesive product, not five separate pages.

10. **Sync slicers.** **View → Sync Slicers**, tick the boxes so Date Range,
    Region, Category, and Segment apply across all 5 pages.

11. **Add Top N filters** to the product/customer ranking visuals (Filters
    pane → Filter type: Top N → 10 → By value: the relevant Sales measure).

12. **Apply conditional formatting** to the Region × Category matrix on
    Page 4 and to the YoY growth card on Page 1 (green/red based on sign).

13. **Add page navigation.** Insert a set of button visuals (or Bookmarks)
    at the top of each page linking to the other 4 pages, so viewers don't
    rely solely on the page tabs.

14. **Test with slicers.** Click through several filter combinations
    (e.g. one region, one category) and confirm every visual updates
    correctly and no card shows a blank or error — a common sign of a
    broken relationship or a measure that isn't using `DIVIDE()` for
    safe division.

15. **Publish.** File → Publish → choose your Power BI workspace. Set up a
    scheduled refresh if the underlying CSVs will be replaced with a live
    data source later.

---

## 6. Design Notes

- **Color:** Pick one accent color for "good" (profit, growth) and one for
  "bad"/attention (declines, low margin) and use them consistently across
  every conditional-formatting rule on the report — don't let color meaning
  shift between pages.
- **Consistency:** Same font, same card style, same axis label size on every
  page. A dashboard that looks hand-assembled page-by-page reads as
  unfinished even if the data is right.
- **Don't overload a page.** 4–6 visuals per page is a good ceiling. If a
  page needs more, it's a sign it should be split into two pages.
