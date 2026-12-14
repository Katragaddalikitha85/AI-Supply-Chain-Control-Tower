
import pandas as pd
import numpy as np

# Load supply chain dataset
file_path = "data/raw/DataCoSupplyChainDataset.csv"

df = pd.read_csv(file_path, encoding="latin1")

# Display basic information
print("\nDATASET LOADED SUCCESSFULLY!")

print("\nDataset Shape:")
print(df.shape)

print("\nFirst 5 Rows:")
print(df.head())

print("\nColumn Names:")
print(df.columns.tolist())

print("\nMissing Values:")
print(df.isnull().sum().sort_values(ascending=False).head(15))

print("\nDataset Information:")
print(df.info())

print("\nBasic Statistics:")
print(df.describe(include="all").T.head(15))
print("\nTOTAL ROWS:", df.shape[0])
print("TOTAL COLUMNS:", df.shape[1])

print("\nALL COLUMN NAMES:")
for col in df.columns:
    print(col)
    # Save column names to a text file
with open("reports/column_names.txt", "w") as f:
    for col in df.columns:
        f.write(col + "\n")

print("\nColumn names saved successfully!")