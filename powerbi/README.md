# Power BI Dashboard — Build Guide

This folder has two ready-to-import CSVs so you can build the dashboard yourself in Power BI
Desktop (free download from Microsoft) and add real screenshots to your GitHub repo:

- `ecommerce_transactions.csv` — order-level transaction data
- `customer_rfm_segments.csv` — one row per customer with RFM scores and segment labels (output of `notebooks/02_customer_segmentation_rfm.ipynb`)

## Steps

1. **Open Power BI Desktop → Get Data → Text/CSV** → import both files above.
2. **Create a relationship**: `Home > Manage Relationships` → link `CustomerID` in
   `ecommerce_transactions` to `CustomerID` in `customer_rfm_segments` (many-to-one).
3. **Add a date table** (recommended): `Modeling > New Table`:
   ```
   DateTable = CALENDAR(MIN(ecommerce_transactions[OrderDate]), MAX(ecommerce_transactions[OrderDate]))
   ```
4. **Suggested DAX measures** (`Modeling > New Measure`):
   ```
   Total Revenue = SUM(ecommerce_transactions[Revenue])
   Total Orders = COUNTROWS(ecommerce_transactions)
   Avg Order Value = DIVIDE([Total Revenue], [Total Orders])
   Churn Rate = DIVIDE(CALCULATE(COUNTROWS(customer_rfm_segments), customer_rfm_segments[Churned]=1), COUNTROWS(customer_rfm_segments))
   Champions Revenue = CALCULATE([Total Revenue], customer_rfm_segments[Segment]="Champions")
   ```
5. **Suggested pages/visuals**:
   - **Overview**: KPI cards (Total Revenue, Total Orders, AOV, Churn Rate) + monthly revenue line chart + revenue-by-category bar chart
   - **Customer Segments**: RFM segment donut/bar chart, segment-by-region matrix, table of top 20 customers by Monetary value
   - **Churn**: Churn Rate by Region and Acquisition Channel (bar charts), Recency distribution histogram
   - **Filters**: slicers for Region, Category, Acquisition Channel, and a date range slicer
6. **Export**: `File > Export > Export to PDF` (or take screenshots) and drop them into the
   `images/` folder, then reference them in the main `README.md` so recruiters can see the
   dashboard without opening Power BI.
7. **Save the `.pbix` file into this folder** before pushing to GitHub, so the actual dashboard
   file is part of your portfolio, not just the data.

## Why this matters for your resume
Having *both* the Python/ML notebooks and an actual Power BI file in the same repo directly
demonstrates the combination you listed on your resume — Python, SQL-style data manipulation,
statistics/ML, and Power BI — in one cohesive, explainable project.
