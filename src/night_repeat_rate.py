
import pandas as pd

df = pd.read_csv("data/processed/orders_clean.csv")

df["created_at"] = pd.to_datetime(df["created_at"])

# Delivered orders since launch
df = df[
    (df["status"] == "DELIVERED") &
    (df["created_at"] >= "2026-09-28") &
    (df["created_at"].dt.hour < 4)
].copy()

# Count night orders per customer
customer_orders = df.groupby("customer_id").agg(
    night_orders=("order_id", "nunique")
)

total_night_customers = len(customer_orders)

repeat_customers = (
    customer_orders["night_orders"] >= 2
).sum()

repeat_rate = (
    repeat_customers / total_night_customers * 100
)

print("NIGHT CUSTOMER REPEAT ANALYSIS")
print("Total night customers:", total_night_customers)
print("Repeat night customers:", repeat_customers)
print("Repeat rate:", round(repeat_rate, 2), "%")
