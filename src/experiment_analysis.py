
import pandas as pd

# Load experiment assignments
assignment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

# Load cleaned orders
orders = pd.read_csv(
    "data/processed/orders_clean.csv"
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"]
)

orders["created_at"] = pd.to_datetime(
    orders["created_at"]
)

# Keep delivered night orders after customer assignment
night_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"].dt.hour < 4)
].copy()

# Join experiment assignment with orders
experiment = night_orders.merge(
    assignment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

# Exclude orders placed before assignment
experiment = experiment[
    experiment["created_at"] >= experiment["assigned_at"]
].copy()

# Customer-level night order count
customer_counts = experiment.groupby(
    ["customer_id", "experiment_group"]
).agg(
    night_orders=("order_id", "nunique")
).reset_index()

# Include every assigned customer, including zero-order customers
users = assignment.merge(
    customer_counts,
    on=["customer_id", "experiment_group"],
    how="left"
)

users["night_orders"] = users["night_orders"].fillna(0)

from scipy.stats import ttest_ind
from statsmodels.stats.weightstats import DescrStatsW, CompareMeans
from statsmodels.stats.proportion import (
    proportions_ztest,
    confint_proportions_2indep
)

# Customer-level order counts
treatment = users[
    users["experiment_group"] == "free_delivery"
]["night_orders"]

control = users[
    users["experiment_group"] == "control"
]["night_orders"]

# 1. Welch t-test for orders per assigned user
test = ttest_ind(
    treatment,
    control,
    equal_var=False
)

# 95% confidence interval for mean difference
comparison = CompareMeans(
    DescrStatsW(treatment),
    DescrStatsW(control)
)

ci_low, ci_high = comparison.tconfint_diff(
    usevar="unequal"
)

difference = treatment.mean() - control.mean()

print("\nSTATISTICAL TEST: ORDERS PER ASSIGNED USER")
print("Treatment mean:", round(treatment.mean(), 4))
print("Control mean:", round(control.mean(), 4))
print("Difference:", round(difference, 4))
print("95% CI:", round(ci_low, 4), "to", round(ci_high, 4))
print("Welch t-test p-value:", test.pvalue)

# 2. Conversion significance test
treatment_buyers = (treatment > 0).sum()
control_buyers = (control > 0).sum()

counts = [treatment_buyers, control_buyers]
sizes = [len(treatment), len(control)]

z_stat, p_value = proportions_ztest(
    counts,
    sizes
)

conv_ci = confint_proportions_2indep(
    treatment_buyers,
    sizes[0],
    control_buyers,
    sizes[1],
    method="newcomb"
)

print("\nCONVERSION RATE SIGNIFICANCE")
print("Treatment conversion:", round(treatment_buyers / sizes[0] * 100, 3), "%")
print("Control conversion:", round(control_buyers / sizes[1] * 100, 3), "%")
print("Difference in percentage points:", round(
    (treatment_buyers / sizes[0] - control_buyers / sizes[1]) * 100, 3
))
print("95% CI (percentage points):", 
      round(conv_ci[0] * 100, 3), "to",
      round(conv_ci[1] * 100, 3))
print("Z-test p-value:", p_value)


# Group-level metrics
summary = users.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    night_buyers=("night_orders", lambda x: (x > 0).sum()),
    total_night_orders=("night_orders", "sum"),
    avg_night_orders_per_user=("night_orders", "mean")
)

summary["conversion_rate_pct"] = (
    summary["night_buyers"] /
    summary["assigned_users"] * 100
)

summary["orders_per_buyer"] = (
    summary["total_night_orders"] /
    summary["night_buyers"]
)

# AOV from delivered night orders
aov = experiment.groupby("experiment_group")["gmv"].mean()

summary["AOV"] = aov

print("\nEXPERIMENT RESULTS: FREE DELIVERY VS CONTROL")
print(summary.round(3).to_string())

# Calculate order lift per assigned user
treatment = summary.loc["free_delivery", "avg_night_orders_per_user"]
control = summary.loc["control", "avg_night_orders_per_user"]

lift = ((treatment - control) / control) * 100

print("\nNight orders per assigned user lift:", round(lift, 2), "%")

# Save results
summary.to_csv(
    "data/processed/experiment_summary.csv"
)

print("\nExperiment summary saved successfully.")
