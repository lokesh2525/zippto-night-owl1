import pandas as pd
from pathlib import Path

folder = Path("data/public")
folder.mkdir(parents=True, exist_ok=True)

overall = pd.DataFrame([
    {
        "time_band": "Day",
        "total_orders": 120000,
        "total_gmv": 60000000,
        "net_revenue": 14500000,
        "variable_cost": 8500000,
        "variable_contribution": 6000000,
        "store_cost": 0,
        "total_contribution": 6000000,
        "contribution_per_order": 50.00,
        "aov": 500.00
    },
    {
        "time_band": "Night",
        "total_orders": 25000,
        "total_gmv": 11000000,
        "net_revenue": 2600000,
        "variable_cost": 1900000,
        "variable_contribution": 700000,
        "store_cost": 900000,
        "total_contribution": -200000,
        "contribution_per_order": -8.00,
        "aov": 440.00
    }
])

city = pd.DataFrame([
    ["Bengaluru", "Day", 30000, 15000000, 3600000, 2100000, 1500000, 0, 1500000, 50, 500],
    ["Bengaluru", "Night", 7000, 3080000, 728000, 532000, 196000, 250000, -54000, -7.71, 440],
    ["Mumbai", "Day", 32000, 16000000, 3840000, 2240000, 1600000, 0, 1600000, 50, 500],
    ["Mumbai", "Night", 6500, 2860000, 676000, 494000, 182000, 250000, -68000, -10.46, 440],
    ["Hyderabad", "Day", 28000, 14000000, 3360000, 1960000, 1400000, 0, 1400000, 50, 500],
    ["Hyderabad", "Night", 5500, 2420000, 572000, 418000, 154000, 200000, -46000, -8.36, 440],
    ["Gurugram", "Day", 30000, 15000000, 3600000, 2100000, 1500000, 0, 1500000, 50, 500],
    ["Gurugram", "Night", 6000, 2640000, 624000, 456000, 168000, 200000, -32000, -5.33, 440]
], columns=[
    "city", "time_band", "total_orders", "total_gmv",
    "net_revenue", "variable_cost", "variable_contribution",
    "store_cost", "total_contribution",
    "contribution_per_order", "aov"
])

overall.to_csv(folder / "demo_overall.csv", index=False)
city.to_csv(folder / "demo_city.csv", index=False)

print("Synthetic demo CSV files created successfully.")
print("These values are illustrative, not actual business results.")
