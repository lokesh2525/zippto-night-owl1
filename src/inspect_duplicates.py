import pandas as pd

df = pd.read_csv("data/raw/orders.csv")

# 1. Inspect duplicate order IDs
duplicates = df[df.duplicated("order_id", keep=False)]

print("\nDuplicate order ID examples:")
print(duplicates.sort_values("order_id").head(10).to_string())

# 2. Inspect refund records
refunds = df[df["status"] == "REFUNDED"]

print("\nTotal refund rows:", len(refunds))
print("\nRefund examples:")
print(refunds.head(10).to_string())

# 3. Check negative GMV rows
negative_gmv = df[df["gmv"] < 0]

print("\nNegative GMV rows:", len(negative_gmv))
print(negative_gmv.head(5).to_string())

# 4. Inspect timestamps from both source systems
print("\nApp timestamps:")
print(df.loc[df["source_system"] == "app",
             "created_at"].head())

print("\nLegacy POS timestamps:")
print(df.loc[df["source_system"] == "legacy_pos",
             "created_at"].head())

# 5. Inspect test orders
print("\nTest order status distribution:")
print(df.loc[df["is_test"] == True, "status"].value_counts())