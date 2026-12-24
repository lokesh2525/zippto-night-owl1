
import pandas as pd

df = pd.read_csv("data/processed/orders_clean.csv")

df["created_at"] = pd.to_datetime(df["created_at"])

# Filter delivered orders since launch
launch_date = pd.Timestamp("2026-09-28")

df = df[
    (df["status"] == "DELIVERED") &
    (df["created_at"] >= launch_date)
].copy()

# Classify night and day
df["hour"] = df["created_at"].dt.hour

df["time_band"] = df["hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

print("DELIVERED ORDERS SINCE LAUNCH")
print("Total orders:", len(df))

print("\nNight vs Day:")
print(df["time_band"].value_counts())

print("\nNight vs Day Percentage:")
print(
    (df["time_band"].value_counts(normalize=True) * 100).round(2)
)

print("\nCity-wise Night vs Day:")
print(
    df.groupby(["city", "time_band"])
    .size()
    .unstack(fill_value=0)
)

print("\nNIGHT VS DAY AOV")

aov = df.groupby("time_band").agg(
    total_gmv=("gmv", "sum"),
    total_orders=("order_id", "nunique")
)

aov["AOV"] = (
    aov["total_gmv"] / aov["total_orders"]
).round(2)

print(aov)


print("\nON-TIME DELIVERY ANALYSIS")

df["on_time"] = (
    df["delivered_minutes"] <= df["promised_minutes"]
)

on_time = df.groupby("time_band").agg(
    total_orders=("order_id", "count"),
    on_time_orders=("on_time", "sum")
)

on_time["on_time_percentage"] = (
    on_time["on_time_orders"] /
    on_time["total_orders"] * 100
).round(2)

print(on_time)
