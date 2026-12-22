
import pandas as pd

df = pd.read_csv("data/processed/orders_clean.csv")

df["created_at"] = pd.to_datetime(df["created_at"])

print("Timestamp range:")
print("Minimum:", df["created_at"].min())
print("Maximum:", df["created_at"].max())

print("\nOrders by hour:")
print(df["created_at"].dt.hour.value_counts().sort_index())

print("\nSample timestamps:")
print(df[["source_system", "created_at"]].head(10))
