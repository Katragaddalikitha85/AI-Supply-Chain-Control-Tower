
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Display settings
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

print("EDA LIBRARIES LOADED SUCCESSFULLY!")

# Load cleaned supply chain dataset

file_path = "data/processed/cleaned_supply_chain.csv"

df = pd.read_csv(file_path)

# Convert shipping date column to datetime

df["shipping date (DateOrders)"] = pd.to_datetime(
    df["shipping date (DateOrders)"],
    errors="coerce"
)

print("Shipping date converted successfully!")


print("\nCLEANED DATASET LOADED SUCCESSFULLY!")

print("Dataset Shape:", df.shape)

print("\nFirst 5 Rows:")
print(df.head())

# Step 5: Dataset Information Analysis

print("\n========== DATASET INFORMATION ==========")

# Check dataset structure
print("\nDataset Information:")
df.info()

# Check total rows and columns
print("\nTotal Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# Check column names
print("\nColumn Names:")
print(df.columns.tolist())

# Check numerical statistics
print("\nNumerical Statistics:")
print(df.describe())

# Step 6: Separate Numerical and Categorical Columns

print("\n========== COLUMN ANALYSIS ==========")

# Identify numerical columns
numerical_columns = df.select_dtypes(
    include=["int64", "float64"]
).columns.tolist()

# Identify categorical columns
categorical_columns = df.select_dtypes(
    include=["object"]
).columns.tolist()

print("\nNumerical Columns:")
print(numerical_columns)

print("\nTotal Numerical Columns:", len(numerical_columns))

print("\nCategorical Columns:")
print(categorical_columns)

print("\nTotal Categorical Columns:", len(categorical_columns))

# Step 7: Sales and Profit Analysis

print("\n========== SALES AND PROFIT ANALYSIS ==========")

# Total Sales
total_sales = df["Sales"].sum()

# Total Profit
total_profit = df["Order Profit Per Order"].sum()

# Average Sales
average_sales = df["Sales"].mean()

# Average Profit
average_profit = df["Order Profit Per Order"].mean()

# Total Orders
total_orders = df["Order Id"].nunique()

print("\nTotal Sales:", round(total_sales, 2))

print("Total Profit:", round(total_profit, 2))

print("Average Sales:", round(average_sales, 2))

print("Average Profit:", round(average_profit, 2))

print("Total Orders:", total_orders)

# Step 8: Sales Analysis by Market

print("\n========== SALES BY MARKET ==========")

# Calculate sales by market
market_sales = df.groupby("Market")["Sales"].sum()

# Sort sales in descending order
market_sales = market_sales.sort_values(
    ascending=False
)

print("\nTotal Sales by Market:")
print(market_sales)

# Calculate profit by market
market_profit = df.groupby("Market")[
    "Order Profit Per Order"
].sum()

print("\nTotal Profit by Market:")
print(market_profit.sort_values(ascending=False))

# Step 9: Visualize Sales by Market

import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))

market_sales.plot(
    kind="bar",
    title="Total Sales by Market"
)

plt.xlabel("Market")
plt.ylabel("Total Sales ($)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("reports/sales_by_market.png")
plt.close()

print("Sales by market chart saved successfully!")
# Step 10: Visualize Profit by Market

plt.figure(figsize=(10, 6))

market_profit.sort_values().plot(
    kind="bar",
    title="Total Profit by Market"
)

plt.xlabel("Market")
plt.ylabel("Total Profit ($)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("reports/profit_by_market.png")
plt.close()

print("Profit by market chart saved successfully!")

# Step 11: Sales and Profit by Product Category

print("\n========== SALES BY PRODUCT CATEGORY ==========")

# Calculate sales by category
category_sales = df.groupby("Category Name")["Sales"].sum()

category_sales = category_sales.sort_values(ascending=False)

print("\nTotal Sales by Category:")
print(category_sales)

# Calculate profit by category
category_profit = df.groupby("Category Name")["Order Profit Per Order"].sum()

category_profit = category_profit.sort_values(ascending=False)

print("\nTotal Profit by Category:")
print(category_profit)

# Step 12: Visualize Sales by Product Category

plt.figure(figsize=(12, 7))

category_sales.sort_values().plot(
    kind="barh",
    title="Total Sales by Product Category"
)

plt.xlabel("Total Sales ($)")
plt.ylabel("Product Category")
plt.tight_layout()

plt.savefig("reports/sales_by_category.png")
plt.close()

print("Sales by category chart saved successfully!")

# Step 13: Visualize Profit by Product Category

plt.figure(figsize=(12, 7))

category_profit.sort_values().plot(
    kind="barh",
    title="Total Profit by Product Category"
)

plt.xlabel("Total Profit ($)")
plt.ylabel("Product Category")
plt.tight_layout()

plt.savefig("reports/profit_by_category.png")
plt.close()

print("Profit by category chart saved successfully!")

# Step 14: Order Status Analysis

print("\n========== ORDER STATUS ANALYSIS ==========")

order_status = df["Order Status"].value_counts()

print("\nOrder Status Distribution:")
print(order_status)

# Visualize order status

plt.figure(figsize=(10, 6))

order_status.plot(
    kind="bar",
    title="Order Status Distribution"
)

plt.xlabel("Order Status")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("reports/order_status_distribution.png")
plt.close()

print("Order status chart saved successfully!")

# Step 15: Shipping Mode Analysis

print("\n========== SHIPPING MODE ANALYSIS ==========")

shipping_mode = df["Shipping Mode"].value_counts()

print("\nShipping Mode Distribution:")
print(shipping_mode)

plt.figure(figsize=(10, 6))

shipping_mode.plot(
    kind="bar",
    title="Shipping Mode Distribution"
)

plt.xlabel("Shipping Mode")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("reports/shipping_mode_distribution.png")
plt.close()

print("Shipping mode chart saved successfully!")

# Step 16: Customer Segment Analysis

print("\n========== CUSTOMER SEGMENT ANALYSIS ==========")

segment_orders = df["Customer Segment"].value_counts()

print("\nOrders by Customer Segment:")
print(segment_orders)

plt.figure(figsize=(10, 6))

segment_orders.plot(
    kind="bar",
    title="Orders by Customer Segment"
)

plt.xlabel("Customer Segment")
plt.ylabel("Number of Orders")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("reports/orders_by_customer_segment.png")
plt.close()

print("Customer segment chart saved successfully!")

# Step 17: Sales by Customer Segment

print("\n========== SALES BY CUSTOMER SEGMENT ==========")

segment_sales = df.groupby("Customer Segment")["Sales"].sum()

segment_sales = segment_sales.sort_values(ascending=False)

print("\nTotal Sales by Customer Segment:")
print(segment_sales)

plt.figure(figsize=(10, 6))

segment_sales.plot(
    kind="bar",
    title="Total Sales by Customer Segment"
)

plt.xlabel("Customer Segment")
plt.ylabel("Total Sales ($)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("reports/sales_by_customer_segment.png")
plt.close()

print("Customer segment sales chart saved successfully!")

# Step 18: Profit by Customer Segment

print("\n========== PROFIT BY CUSTOMER SEGMENT ==========")

segment_profit = df.groupby("Customer Segment")[
    "Order Profit Per Order"
].sum()

segment_profit = segment_profit.sort_values(ascending=False)

print("\nTotal Profit by Customer Segment:")
print(segment_profit)

plt.figure(figsize=(10, 6))

segment_profit.plot(
    kind="bar",
    title="Total Profit by Customer Segment"
)

plt.xlabel("Customer Segment")
plt.ylabel("Total Profit ($)")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("reports/profit_by_customer_segment.png")
plt.close()

print("Customer segment profit chart saved successfully!")

# Step 19: Monthly Sales Trend Analysis

print("\n========== MONTHLY SALES TREND ==========")

df["Month"] = df["shipping date (DateOrders)"].dt.to_period("M")

monthly_sales = df.groupby("Month")["Sales"].sum()

print("\nMonthly Sales:")
print(monthly_sales)

plt.figure(figsize=(14, 6))

monthly_sales.plot(
    kind="line",
    marker="o",
    title="Monthly Sales Trend"
)

plt.xlabel("Month")
plt.ylabel("Total Sales ($)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("reports/monthly_sales_trend.png")
plt.close()

print("Monthly sales trend chart saved successfully!")
# Step 20: Top 10 Products by Sales

print("\n========== TOP 10 PRODUCTS BY SALES ==========")

top_products = df.groupby("Product Name")["Sales"].sum()

top_products = top_products.sort_values(
    ascending=False
).head(10)

print("\nTop 10 Products:")
print(top_products)

# Visualize Top 10 Products

plt.figure(figsize=(12, 7))

top_products.sort_values().plot(
    kind="barh",
    title="Top 10 Products by Sales"
)

plt.xlabel("Total Sales ($)")
plt.ylabel("Product Name")
plt.tight_layout()

plt.savefig("reports/top_10_products_by_sales.png")
plt.close()

print("Top 10 products chart saved successfully!")
