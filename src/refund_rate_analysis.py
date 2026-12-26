
import pandas as pd

# Load cleaned data
orders = pd.read_csv("data/processed/orders_clean.csv")
refunds = pd.read_csv("data/processed/refunds_clean.csv")

orders["created_at"] = pd.to_datetime(orders["created_at"])
refunds["created_at_original"] = pd.to_datetime(
    refunds["created_at_original"]
)

launch_date = pd.Timestamp("2026-09-28")

# Original delivered orders since launch
orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= launch_date)
].copy()

orders["time_band"] = orders["created_at"].dt.hour.apply(
    lambda h: "Night" if h < 4 else "Day"
)

# Link refunds to original orders
refunds = refunds.merge(
    orders[["order_id", "time_band", "gmv"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

# Calculate original delivered GMV
gmv_summary = orders.groupby("time_band")["gmv"].sum()

# Refund GMV is negative in source data
refunds["refund_amount"] = refunds["gmv_refund"].abs()

refund_summary = refunds.groupby(
    "time_band"
)["refund_amount"].sum()

result = pd.DataFrame({
    "delivered_gmv": gmv_summary,
    "refunded_gmv": refund_summary
}).fillna(0)

result["refund_rate_percentage"] = (
    result["refunded_gmv"] /
    result["delivered_gmv"] * 100
).round(2)

print("NIGHT VS DAY REFUND ANALYSIS")
print(result.round(2).to_string())

print("\nTotal linked refund records:", len(refunds))
print("Total refunded GMV:", round(refunds["refund_amount"].sum(), 2))

result.to_csv(
    "data/processed/refund_rate_summary.csv"
)

print("\nRefund analysis saved successfully.")
