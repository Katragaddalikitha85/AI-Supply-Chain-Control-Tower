
import pandas as pd
import numpy as np
import os

# Load the original dataset
file_path = "data/raw/DataCoSupplyChainDataset.csv"

df = pd.read_csv(file_path, encoding="latin1")

print("DATASET LOADED SUCCESSFULLY!")
print("Original Shape:", df.shape)

# Create a copy for preprocessing
df_clean = df.copy()

print("\nPreprocessing started!")

# Step 2: Missing Value Analysis

print("\n========== MISSING VALUE ANALYSIS ==========")

missing_values = df_clean.isnull().sum()

missing_percentage = (
    df_clean.isnull().mean() * 100
).round(2)

missing_report = pd.DataFrame({
    "Missing Values": missing_values,
    "Missing Percentage": missing_percentage
})

missing_report = missing_report.sort_values(
    by="Missing Values",
    ascending=False
)

print(missing_report)

# Save missing value report
missing_report.to_csv(
    "reports/missing_values_report.csv"
)

print("\nMissing value report saved successfully!")

# Step 3: Identify columns with missing values

columns_with_missing = missing_report[
    missing_report["Missing Values"] > 0
]

print("\n========== COLUMNS WITH MISSING VALUES ==========")
print(columns_with_missing)

print("\nTotal columns with missing values:",
      len(columns_with_missing))

print("Total missing cells:",
      df_clean.isnull().sum().sum())

# Step 4: Handle Missing Values

# Drop columns with excessive missing values
df_clean = df_clean.drop(
    columns=["Product Description", "Order Zipcode"]
)


# Fill missing customer last names
df_clean["Customer Lname"] = (
    df_clean["Customer Lname"].fillna("Unknown")
)

print("\n========== MISSING VALUES AFTER CLEANING ==========")

print(df_clean.isnull().sum()[
    df_clean.isnull().sum() > 0
])

print("\nUpdated Dataset Shape:", df_clean.shape)

# Step 5: Duplicate Detection

print("\n========== DUPLICATE ANALYSIS ==========")

duplicate_count = df_clean.duplicated().sum()

print("Total duplicate rows:", duplicate_count)

# Remove duplicate rows
df_clean = df_clean.drop_duplicates()

print("Duplicates removed:", duplicate_count)

print("Dataset shape after duplicate removal:",
      df_clean.shape)
# Step 6: Date Conversion

print("\n========== DATE CONVERSION ==========")

df_clean["shipping date (DateOrders)"] = pd.to_datetime(
    df_clean["shipping date (DateOrders)"],
    errors="coerce"
)

print("Date conversion completed!")

print(df_clean["shipping date (DateOrders)"].dtype)

print("Dataset Shape:", df_clean.shape)
# Step 7: Save Cleaned Dataset

output_path = "data/processed/cleaned_supply_chain.csv"

df_clean.to_csv(output_path, index=False)

print("\nCleaned dataset saved successfully!")
print("Final Dataset Shape:", df_clean.shape)
# Step 8: Verify Cleaned Dataset

df_check = pd.read_csv(
    "data/processed/cleaned_supply_chain.csv"
)

print("\nCLEANED DATASET VERIFICATION")
print("Shape:", df_check.shape)
print("Missing Values:", df_check.isnull().sum().sum())
print("Duplicate Rows:", df_check.duplicated().sum())

print("\nDataset verification completed!")
# Step 9: Handle Remaining Missing Values

print("\nREMAINING MISSING VALUES")

print(df_clean[df_clean.isnull().any(axis=1)].head())

df_clean["Customer Zipcode"] = (
    df_clean["Customer Zipcode"].fillna(0)
)

print("\nMissing Values After Final Cleaning:")
print(df_clean.isnull().sum().sum())
# Step 10: Update Final Cleaned Dataset

df_clean.to_csv(
    "data/processed/cleaned_supply_chain.csv",
    index=False
)

print("Final cleaned dataset updated successfully!")

