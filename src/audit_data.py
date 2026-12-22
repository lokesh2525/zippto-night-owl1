import pandas as pd
from pathlib import Path

# Load raw orders
df = pd.read_csv("data/raw/orders.csv")

print("=" * 50)
print("ZIPT0 NIGHT OWL - DATA QUALITY AUDIT")
print("=" * 50)

# 1. Total raw rows
print("\n1. Total raw rows:", len(df))

# 2. Exact duplicate rows
print("\n2. Exact duplicate rows:", df.duplicated().sum())

# 3. Duplicate order IDs
print("\n3. Duplicate order IDs:",
      df["order_id"].duplicated().sum())

# 4. Order status distribution
print("\n4. Order status distribution:")
print(df["status"].value_counts())

# 5. Source system distribution
print("\n5. Source system distribution:")
print(df["source_system"].value_counts())

# 6. UTC timestamps
utc_count = df["created_at"].str.endswith("Z", na=False).sum()
print("\n6. UTC timestamp rows:", utc_count)

# 7. Test orders
print("\n7. Test order rows:", df["is_test"].sum())

# 8. City spellings
print("\n8. Raw city distribution:")
print(df["city"].value_counts())

# 9. Refund rows
refunds = df[df["status"] == "REFUNDED"]
print("\n9. Refund rows:", len(refunds))
print("Total refund GMV:", round(refunds["gmv"].sum(), 2))

# 10. Night-enabled stores
stores = pd.read_csv("data/raw/stores.csv")
print("\n10. Night-enabled stores:",
      stores["night_enabled"].sum())

print("\nAudit completed successfully!")