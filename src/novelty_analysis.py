
import pandas as pd
from scipy.stats import ttest_ind

# Load data
assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders = pd.read_csv(
    "data/processed/orders_clean.csv"
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

orders["created_at"] = pd.to_datetime(
    orders["created_at"]
)

# Delivered night orders after assignment
night_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"].dt.hour < 4)
].copy()

experiment = night_orders.merge(
    assignment,
    on="customer_id",
    how="inner"
)

experiment = experiment[
    experiment["created_at"] >= experiment["assigned_at"]
].copy()

# Divide experiment into two periods
experiment["days_since_assignment"] = (
    experiment["created_at"] -
    experiment["assigned_at"]
).dt.days

experiment["period"] = experiment[
    "days_since_assignment"
].apply(
    lambda x: "First 28 days" if x < 28 else "After 28 days"
)

# Count orders per assigned customer per period
for period in ["First 28 days", "After 28 days"]:

    period_orders = experiment[
        experiment["period"] == period
    ]

    counts = period_orders.groupby(
        ["customer_id", "experiment_group"]
    )["order_id"].nunique().reset_index()

    counts = assignment[
        ["customer_id", "experiment_group"]
    ].merge(
        counts,
        on=["customer_id", "experiment_group"],
        how="left"
    )

    counts["order_id"] = counts["order_id"].fillna(0)

    summary = counts.groupby("experiment_group")["order_id"].mean()

    treatment = counts[
        counts["experiment_group"] == "free_delivery"
    ]["order_id"]

    control = counts[
        counts["experiment_group"] == "control"
    ]["order_id"]

    lift = (
        (summary["free_delivery"] - summary["control"])
        / summary["control"] * 100
    )

    test = ttest_ind(
        treatment,
        control,
        equal_var=False
    )

    print("\n", period)
    print("Control orders/user:", round(summary["control"], 4))
    print("Treatment orders/user:", round(summary["free_delivery"], 4))
    print("Lift:", round(lift, 2), "%")
    print("P-value:", test.pvalue)
