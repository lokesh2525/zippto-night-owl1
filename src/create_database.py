
import duckdb

con = duckdb.connect("data/processed/zippto.duckdb")

con.execute("""
CREATE OR REPLACE TABLE orders_clean AS
SELECT *
FROM read_csv_auto('data/processed/orders_clean.csv');
""")

con.execute("""
CREATE OR REPLACE TABLE refunds_clean AS
SELECT *
FROM read_csv_auto('data/processed/refunds_clean.csv');
""")

con.execute("""
CREATE OR REPLACE TABLE customers AS
SELECT *
FROM read_csv_auto('data/raw/customers.csv');
""")

con.execute("""
CREATE OR REPLACE TABLE experiment_assignment AS
SELECT *
FROM read_csv_auto('data/raw/experiment_assignment.csv');
""")

print("Database created successfully!")

print("\nOrders count:")
print(con.execute(
    "SELECT COUNT(*) FROM orders_clean"
).fetchone()[0])

con.close()
