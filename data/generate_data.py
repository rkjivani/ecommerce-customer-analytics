"""
generate_data.py
-----------------
Generates a realistic, synthetic e-commerce transactions dataset for this
portfolio project. Data is synthetically generated (not scraped or copied
from a real company) but built to reflect real-world patterns: seasonal
sales spikes, repeat-customer behavior, varied order values, and a
customer churn signal — so it supports genuine EDA, RFM segmentation,
and a churn-prediction model.

Run: python generate_data.py
Output: ecommerce_transactions.csv (in this folder)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

N_CUSTOMERS = 1200
N_ORDERS = 9000
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2025, 12, 31)

CATEGORIES = ["Electronics", "Home & Kitchen", "Apparel", "Beauty", "Sports & Outdoors", "Books", "Toys"]
REGIONS = ["Northeast", "Midwest", "South", "West"]
CHANNELS = ["Organic Search", "Paid Ads", "Email", "Social Media", "Direct", "Referral"]

# --- Customers ---
customer_ids = [f"CUST{str(i).zfill(5)}" for i in range(1, N_CUSTOMERS + 1)]
signup_dates = [START_DATE + timedelta(days=np.random.randint(0, 500)) for _ in customer_ids]
regions = np.random.choice(REGIONS, size=N_CUSTOMERS, p=[0.24, 0.22, 0.30, 0.24])
acq_channel = np.random.choice(CHANNELS, size=N_CUSTOMERS, p=[0.28, 0.20, 0.15, 0.17, 0.12, 0.08])

# assign each customer a "loyalty" propensity -> drives order frequency & churn
loyalty_score = np.clip(np.random.beta(2, 5, size=N_CUSTOMERS), 0, 1)

customers = pd.DataFrame({
    "CustomerID": customer_ids,
    "SignupDate": signup_dates,
    "Region": regions,
    "AcquisitionChannel": acq_channel,
    "_loyalty": loyalty_score,
})

# --- Orders ---
days_range = (END_DATE - START_DATE).days

def seasonal_weight(day_offset):
    # Nov/Dec holiday bump + mild summer dip
    date = START_DATE + timedelta(days=day_offset)
    month = date.month
    if month in (11, 12):
        return 1.9
    if month in (6, 7):
        return 0.8
    return 1.0

day_weights = np.array([seasonal_weight(d) for d in range(days_range + 1)])
day_weights = day_weights / day_weights.sum()

# customers with higher loyalty generate proportionally more orders
cust_weights = customers["_loyalty"].values + 0.05
cust_weights = cust_weights / cust_weights.sum()

order_customer_idx = np.random.choice(N_CUSTOMERS, size=N_ORDERS, p=cust_weights)
order_day_offset = np.random.choice(days_range + 1, size=N_ORDERS, p=day_weights)

rows = []
for i in range(N_ORDERS):
    c_idx = order_customer_idx[i]
    cust = customers.iloc[c_idx]
    order_date = START_DATE + timedelta(days=int(order_day_offset[i]))
    if order_date < cust["SignupDate"]:
        order_date = cust["SignupDate"] + timedelta(days=np.random.randint(0, 30))

    category = np.random.choice(CATEGORIES, p=[0.20, 0.16, 0.18, 0.12, 0.12, 0.12, 0.10])
    base_price = {
        "Electronics": 180, "Home & Kitchen": 65, "Apparel": 45,
        "Beauty": 30, "Sports & Outdoors": 70, "Books": 18, "Toys": 28,
    }[category]
    unit_price = round(max(4, np.random.gamma(4, base_price / 4)), 2)
    quantity = np.random.choice([1, 1, 1, 2, 2, 3], p=[0.42, 0.2, 0.13, 0.13, 0.07, 0.05])
    discount_pct = np.random.choice([0, 0, 0, 5, 10, 15, 20], p=[0.45, 0.1, 0.1, 0.13, 0.1, 0.07, 0.05])
    revenue = round(unit_price * quantity * (1 - discount_pct / 100), 2)

    rows.append({
        "OrderID": f"ORD{str(i+1).zfill(6)}",
        "CustomerID": cust["CustomerID"],
        "OrderDate": order_date.date().isoformat(),
        "Category": category,
        "UnitPrice": unit_price,
        "Quantity": int(quantity),
        "DiscountPct": int(discount_pct),
        "Revenue": revenue,
        "Region": cust["Region"],
        "AcquisitionChannel": cust["AcquisitionChannel"],
    })

orders = pd.DataFrame(rows).sort_values("OrderDate").reset_index(drop=True)

# --- Churn label: customers with no order in the last 90 days of the observation window,
# and who joined more than 90 days before the window end, are considered churned ---
last_date = pd.to_datetime(orders["OrderDate"]).max()
last_order_per_cust = pd.to_datetime(orders.groupby("CustomerID")["OrderDate"].max())
customers["LastOrderDate"] = customers["CustomerID"].map(last_order_per_cust)
customers["LastOrderDate"] = customers["LastOrderDate"].fillna(pd.to_datetime(customers["SignupDate"]))
customers["DaysSinceLastOrder"] = (last_date - customers["LastOrderDate"]).dt.days
eligible = (last_date - pd.to_datetime(customers["SignupDate"])).dt.days > 90
customers["Churned"] = np.where(eligible & (customers["DaysSinceLastOrder"] > 90), 1, 0)

customers = customers.drop(columns=["_loyalty"])

orders.to_csv("ecommerce_transactions.csv", index=False)
customers.to_csv("customers.csv", index=False)

print(f"Generated {len(orders)} orders across {len(customers)} customers.")
print(f"Churn rate: {customers['Churned'].mean():.1%}")
