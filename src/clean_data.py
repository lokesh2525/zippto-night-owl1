
import pandas as pd
from pathlib import Path

# Create output folder
Path("data/processed").mkdir(parents=True, exist_ok=True)

# Load raw data
df = pd.read_csv("data/raw/orders.csv")

print("RAW ROWS:", len(df))

# 1. Standardize city names
city_map = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city"] = (
    df["city"].astype(str).str.strip().str.lower().map(city_map)
)

# 2. Convert timestamps to IST
df["created_at"] = pd.to_datetime(
    df["created_at"], errors="coerce", format="mixed"
)

legacy = df["source_system"] == "legacy_pos"

df.loc[legacy, "created_at"] = (
    pd.to_datetime(
        df.loc[legacy, "created_at"], utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)

# 3. Separate refunds
refunds = df[df["status"] == "REFUNDED"].copy()
orders = df[df["status"] != "REFUNDED"].copy()

# 4. Remove duplicate refund IDs
refunds = refunds.drop_duplicates(
    subset="order_id", keep="first"
)

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

# 5. Remove duplicate original order IDs
orders = orders.drop_duplicates(
    subset="order_id", keep="first"
)

# 6. Exclude test orders
orders = orders[
    orders["is_test"].astype(str).str.lower().isin(["false", "0"])
].copy()

# 7. Link refunds to original orders
refunds = refunds.merge(
    orders[["order_id", "city", "created_at"]],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    indicator=True
)

print("Matched original orders:", (refunds["_merge"] == "both").sum())
print("Unmatched original orders:", (refunds["_merge"] == "left_only").sum())

# Save cleaned files
orders.to_csv("data/processed/orders_clean.csv", index=False)
refunds.to_csv("data/processed/refunds_clean.csv", index=False)

print("\nCLEANING SUMMARY")
print("Clean orders:", len(orders))
print("Clean refunds:", len(refunds))
print("Unmatched refunds:", (refunds["_merge"] == "left_only").sum())
print("Orders by status:")
print(orders["status"].value_counts())
print("\nFiles saved successfully.")