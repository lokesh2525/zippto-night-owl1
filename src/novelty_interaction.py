
import pandas as pd
import statsmodels.formula.api as smf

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

night = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"].dt.hour < 4)
].merge(
    assignment,
    on="customer_id",
    how="inner"
)

night = night[
    night["created_at"] >= night["assigned_at"]
].copy()

night["days_since_assignment"] = (
    night["created_at"] - night["assigned_at"]
).dt.days

night["period"] = (
    night["days_since_assignment"] >= 28
).astype(int)

# Count orders for every customer in both periods
rows = []

for _, user in assignment.iterrows():
    customer_orders = night[
        night["customer_id"] == user["customer_id"]
    ]

    for period in [0, 1]:
        count = (
            customer_orders["period"] == period
        ).sum()

        rows.append({
            "customer_id": user["customer_id"],
            "treatment": int(
                user["experiment_group"] == "free_delivery"
            ),
            "period": period,
            "orders": count
        })

panel = pd.DataFrame(rows)

# Treatment × period interaction
model = smf.ols(
    "orders ~ treatment * period",
    data=panel
).fit(cov_type="HC3")

print("\nNOVELTY INTERACTION TEST")
print(model.summary())

print("\nInteraction coefficient:", model.params["treatment:period"])
print("Interaction p-value:", model.pvalues["treatment:period"])
print("Interaction 95% CI:")
print(model.conf_int().loc["treatment:period"])
