# Day 4 - SQL Database Setup

import pandas as pd
import sqlite3
import os

print("SQL LIBRARIES LOADED SUCCESSFULLY!")

# Load cleaned supply chain dataset

file_path = "data/processed/cleaned_supply_chain.csv"

df = pd.read_csv(file_path)

print("\nCLEANED DATASET LOADED SUCCESSFULLY!")

print("Dataset Shape:", df.shape)

print("\nFirst 5 Rows:")
print(df.head())
# Step 3: Create SQLite Database

# Create database folder if it doesn't exist
os.makedirs("sql", exist_ok=True)

# Database path
db_path = "sql/supply_chain.db"

# Connect to SQLite database
conn = sqlite3.connect(db_path)

print("\nSQL DATABASE CREATED SUCCESSFULLY!")
# Step 4: Load Dataset into SQLite Database

df.to_sql(
    "supply_chain",
    conn,
    if_exists="replace",
    index=False
)

print("\nDATASET INSERTED INTO SQL DATABASE SUCCESSFULLY!")

# Verify total records

cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM supply_chain")

total_records = cursor.fetchone()[0]

print("Total Records in SQL Database:", total_records)