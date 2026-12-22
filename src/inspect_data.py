import pandas as pd
from pathlib import Path

data_path = Path("data/raw")

for file in data_path.rglob("*.csv"):
    df = pd.read_csv(file)

    print("\nFILE:", file.name)
    print("Rows and columns:", df.shape)
    print("Columns:", df.columns.tolist())
    print(df.head())
    print("Missing values:")
    print(df.isnull().sum())