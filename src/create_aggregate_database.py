import duckdb
import json
import os
import pandas as pd

SOURCE_DB = "data/processed/zippto.duckdb"
OUTPUT_DB = "data/processed/zippto_aggregates.duckdb"

LAUNCH_DATE = "2026-09-28"

with open("data/raw/cost_sheet.json", encoding="utf-8") as f:
    costs = json.load(f)

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = costs["night_store_cost_per_store_per_night_inr"]

rider = pd.read_csv("data/raw/cost_rider_by_hour.csv")
stores = pd.read_csv("data/raw/stores.csv")

if os.path.exists(OUTPUT_DB):
    raise FileExistsError(
        f"{OUTPUT_DB} already exists. Refusing to overwrite."
    )

source = duckdb.connect(SOURCE_DB, read_only=True)
out = duckdb.connect(OUTPUT_DB)

try:
    orders = source.execute("""
        SELECT city, created_at, status, gmv, discount,
               delivery_fee, promised_minutes, delivered_minutes
        FROM orders_clean
        WHERE created_at >= ?
          AND status IN ('DELIVERED', 'CANCELLED', 'REFUNDED')
    """, [LAUNCH_DATE]).fetchdf()

    orders["created_at"] = pd.to_datetime(orders["created_at"])
    orders["hour"] = orders["created_at"].dt.hour
    orders["time_band"] = orders["hour"].apply(
        lambda h: "Night" if 0 <= h < 4 else "Day"
    )

    rider_map = dict(zip(
        rider["hour"], rider["rider_cost_per_order"]
    ))
    orders["rider_cost"] = orders["hour"].map(rider_map)

    delivered = orders[orders["status"] == "DELIVERED"].copy()

    delivered["net_revenue"] = (
        gross_margin * (delivered["gmv"] - delivered["discount"])
        + delivered["delivery_fee"]
    )
    delivered["variable_cost"] = (
        delivered["rider_cost"] + packaging_cost
    )
    delivered["variable_contribution"] = (
        delivered["net_revenue"] - delivered["variable_cost"]
    )

    last_date = delivered["created_at"].dt.normalize().max()
    nights = (last_date - pd.Timestamp(LAUNCH_DATE)).days + 1

    enabled = stores[stores["night_enabled"].astype(str).str.lower() == "true"]
    city_store_counts = enabled.groupby("city").size().to_dict()

    def summarize(frame, group_columns):
        result = frame.groupby(group_columns, dropna=False).agg(
            total_orders=("net_revenue", "size"),
            total_gmv=("gmv", "sum"),
            total_discount=("discount", "sum"),
            net_revenue=("net_revenue", "sum"),
            variable_cost=("variable_cost", "sum"),
            variable_contribution=("variable_contribution", "sum")
        ).reset_index()

        result["store_cost"] = 0.0

        for idx, row in result.iterrows():
            if row["time_band"] == "Night":
                if "city" in result.columns:
                    count = city_store_counts.get(row["city"], 0)
                else:
                    count = len(enabled)
                result.loc[idx, "store_cost"] = (
                    count * nights * night_store_cost
                )

        result["total_contribution"] = (
            result["variable_contribution"] - result["store_cost"]
        )
        result["contribution_per_order"] = (
            result["total_contribution"] / result["total_orders"]
        )
        result["aov"] = result["total_gmv"] / result["total_orders"]

        return result.round(2)

    overall = summarize(delivered, ["time_band"])
    city = summarize(delivered, ["city", "time_band"])

    out.register("overall_df", overall)
    out.execute("CREATE TABLE overall_summary AS SELECT * FROM overall_df")
    out.unregister("overall_df")

    out.register("city_df", city)
    out.execute("CREATE TABLE city_summary AS SELECT * FROM city_df")
    out.unregister("city_df")

    out.execute("""
        CREATE TABLE project_metadata AS
        SELECT
            'Aggregate-only public dataset' AS dataset_type,
            '2026-09-28' AS launch_date,
            ? AS last_data_date,
            ? AS nights_in_analysis
    """, [str(last_date.date()), nights])

    print("Aggregate database created:", OUTPUT_DB)
    print("Overall summary rows:", len(overall))
    print("City summary rows:", len(city))
    print("\nOVERALL SUMMARY")
    print(overall.to_string(index=False))
    print("\nCITY SUMMARY")
    print(city.to_string(index=False))

finally:
    source.close()
    out.close()
