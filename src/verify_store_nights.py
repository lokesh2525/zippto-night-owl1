
import pandas as pd

orders = pd.read_csv("data/processed/orders_clean.csv")
stores = pd.read_csv("data/raw/stores.csv")

orders["created_at"] = pd.to_datetime(orders["created_at"])

orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_at"] >= "2026-09-28") &
    (orders["created_at"].dt.hour < 4)
].copy()

orders["order_date"] = orders["created_at"].dt.normalize()

enabled = stores[stores["night_enabled"] == True]

dates = pd.date_range("2026-09-28", orders["order_date"].max())

all_store_nights = pd.MultiIndex.from_product(
    [enabled["store_id"], dates],
    names=["store_id", "order_date"]
)

actual_store_nights = pd.MultiIndex.from_frame(
    orders[["store_id", "order_date"]].drop_duplicates()
)

missing = all_store_nights.difference(actual_store_nights)

print("Expected store-nights:", len(all_store_nights))
print("Store-nights with orders:", len(actual_store_nights))
print("Zero-order store-nights:", len(missing))

print("\nSample zero-order store-nights:")
print(missing[:20].tolist())
