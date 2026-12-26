
import pandas as pd
import json

# Read cost sheet
with open("data/raw/cost_sheet.json", "r") as f:
    costs = json.load(f)

print("COST SHEET:")
print(costs)

# Read rider cost
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

print("\nRIDER COST BY HOUR:")
print(rider_cost.to_string(index=False))

# Read store information
stores = pd.read_csv("data/raw/stores.csv")

print("\nSTORE INFORMATION:")
print(stores.to_string(index=False))

print("\nNight enabled stores:")
print(stores["night_enabled"].value_counts())
