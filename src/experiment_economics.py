
import pandas as pd
import json

assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders = pd.read_csv(
    "data/processed/orders_clean.csv"
)

rider_costs = pd.read_csv(
    "data/raw/cost_rider_by_hour.csv"
)

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

orders["created_at"] = pd.to_datetime(orders["created_at"])
assignment["assigned_at"] = pd.to_datetime(assignment["assigned_at"])

# Delivered night orders after assignment
orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"].dt.hour < 4)
].copy()

orders = orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

orders = orders[
    orders["created_at"] >= orders["assigned_at"]
].copy()

orders["hour"] = orders["created_at"].dt.hour

orders = orders.merge(
    rider_costs,
    on="hour",
    how="left"
)

# Calculate contribution before fixed store cost
orders["net_revenue"] = (
    costs["gross_margin_on_goods"] *
    (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["variable_cost"] = (
    orders["rider_cost_per_order"] +
    costs["packaging_cost_per_order"]
)

orders["contribution"] = (
    orders["net_revenue"] - orders["variable_cost"]
)

# Group results
summary = orders.groupby("experiment_group").agg(
    orders=("order_id", "nunique"),
    total_gmv=("gmv", "sum"),
    total_net_revenue=("net_revenue", "sum"),
    total_contribution=("contribution", "sum")
)

summary["AOV"] = summary["total_gmv"] / summary["orders"]

summary["contribution_per_order"] = (
    summary["total_contribution"] / summary["orders"]
)

print("\nEXPERIMENT ECONOMICS")
print(summary.round(2).to_string())

print("\nNote: Contribution excludes night store fixed cost.")
