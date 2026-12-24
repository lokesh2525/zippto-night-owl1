
import pandas as pd
import json

# Load cost sheet
with open("data/raw/cost_sheet.json", "r") as f:
    costs = json.load(f)

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = costs["night_store_cost_per_store_per_night_inr"]

# Load data
orders = pd.read_csv("data/processed/orders_clean.csv")
rider_costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")
stores = pd.read_csv("data/raw/stores.csv")

orders["created_at"] = pd.to_datetime(orders["created_at"])

# Delivered orders since launch
launch_date = pd.Timestamp("2026-09-28")

orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= launch_date)
].copy()

# Extract hour and date
orders["hour"] = orders["created_at"].dt.hour
orders["order_date"] = orders["created_at"].dt.normalize()

# Night / Day classification
orders["time_band"] = orders["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

# Merge rider cost
orders = orders.merge(
    rider_costs,
    on="hour",
    how="left"
)

# Calculate revenue and variable costs
orders["net_revenue"] = (
    gross_margin * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["variable_cost"] = (
    orders["rider_cost_per_order"] + packaging_cost
)

orders["variable_contribution"] = (
    orders["net_revenue"] - orders["variable_cost"]
)

# Create all enabled store-night combinations
enabled_stores = stores[
    stores["night_enabled"] == True
].copy()

last_date = orders["order_date"].max()

dates = pd.date_range(
    start=launch_date,
    end=last_date,
    freq="D"
)

calendar = pd.DataFrame({"order_date": dates})

enabled_stores["_key"] = 1
calendar["_key"] = 1

store_nights = enabled_stores.merge(
    calendar,
    on="_key"
).drop(columns="_key")

# Count delivered night orders per store-night
night_orders = orders[
    orders["time_band"] == "Night"
].groupby(
    ["store_id", "order_date"]
).size().reset_index(name="delivered_orders")

store_nights = store_nights.merge(
    night_orders,
    on=["store_id", "order_date"],
    how="left"
)

store_nights["delivered_orders"] = (
    store_nights["delivered_orders"].fillna(0)
)

store_nights["store_cost"] = night_store_cost

store_nights["allocated_cost_per_order"] = (
    store_nights["store_cost"] /
    store_nights["delivered_orders"].replace(0, pd.NA)
)

# Store-night summary
total_store_cost = store_nights["store_cost"].sum()

zero_order_store_nights = (
    store_nights["delivered_orders"] == 0
).sum()

unallocated_cost = (
    store_nights.loc[
        store_nights["delivered_orders"] == 0,
        "store_cost"
    ].sum()
)

# Calculate total contribution by time band
summary = orders.groupby("time_band").agg(
    total_orders=("order_id", "nunique"),
    net_revenue=("net_revenue", "sum"),
    variable_cost=("variable_cost", "sum"),
    variable_contribution=("variable_contribution", "sum")
)

# Apply all night store costs, including zero-order store-nights
summary["store_cost"] = 0.0
summary.loc["Night", "store_cost"] = total_store_cost

summary["total_contribution"] = (
    summary["variable_contribution"] - summary["store_cost"]
)

summary["contribution_per_order"] = (
    summary["total_contribution"] / summary["total_orders"]
)

print("\nCONTRIBUTION MARGIN: NIGHT VS DAY")
print(summary.round(2).to_string())

print("\nSTORE-NIGHT VALIDATION")
print("Enabled stores:", len(enabled_stores))
print("Number of nights:", len(dates))
print("Total store-nights:", len(store_nights))
print("Zero-order store-nights:", zero_order_store_nights)
print("Total night store cost: ₹", round(total_store_cost, 2))
print("Unallocated zero-order store cost: ₹", round(unallocated_cost, 2))

# Save outputs
summary.to_csv(
    "data/processed/contribution_summary.csv"
)

store_nights.to_csv(
    "data/processed/store_night_costs.csv",
    index=False
)

print("\nContribution analysis files saved successfully.")


print("\nCITY-WISE CONTRIBUTION ANALYSIS")

city_summary = orders.groupby(
    ["city", "time_band"]
).agg(
    total_orders=("order_id", "nunique"),
    net_revenue=("net_revenue", "sum"),
    variable_cost=("variable_cost", "sum"),
    variable_contribution=("variable_contribution", "sum")
).reset_index()

# Fixed night store cost by city
city_store_cost = store_nights.groupby("city")[
    "store_cost"
].sum()

city_summary["store_cost"] = city_summary.apply(
    lambda row: city_store_cost.get(row["city"], 0)
    if row["time_band"] == "Night" else 0,
    axis=1
)

city_summary["total_contribution"] = (
    city_summary["variable_contribution"]
    - city_summary["store_cost"]
)

city_summary["contribution_per_order"] = (
    city_summary["total_contribution"]
    / city_summary["total_orders"]
).round(2)

print(city_summary.round(2).to_string(index=False))

city_summary.to_csv(
    "data/processed/city_contribution.csv",
    index=False
)

