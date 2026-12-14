import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect("sql/supply_chain.db")
# Check actual database column names

cursor = conn.cursor()

cursor.execute("PRAGMA table_info(supply_chain)")

for column in cursor.fetchall():
    print(column[1])
    
print("CONNECTED TO SQL DATABASE SUCCESSFULLY!")

# Read first 10 records
query = """
SELECT *
FROM supply_chain
LIMIT 10;
"""

df = pd.read_sql_query(query, conn)

print("\nFIRST 10 RECORDS:")
print(df)
# Step 6: Sales and Profit by Market

query = """
SELECT
    Market,
    ROUND(SUM(Sales), 2) AS Total_Sales,
    ROUND(SUM("Order Profit Per Order"), 2) AS Total_Profit
FROM supply_chain
GROUP BY Market
ORDER BY Total_Sales DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nSALES AND PROFIT BY MARKET:")
print(result)
# Step 7: Sales by Product Category

query = """
SELECT
    "Category Name",
    ROUND(SUM(Sales), 2) AS Total_Sales
FROM supply_chain
GROUP BY "Category Name"
ORDER BY Total_Sales DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nSALES BY PRODUCT CATEGORY:")
print(result)

# Step 8: Order Status Analysis

query = """
SELECT
    "Order Status",
    COUNT(*) AS Total_Orders
FROM supply_chain
GROUP BY "Order Status"
ORDER BY Total_Orders DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nORDER STATUS ANALYSIS:")
print(result)

# Step 9: Shipping Mode Analysis

query = """
SELECT
    "Shipping Mode",
    COUNT(*) AS Total_Orders,
    ROUND(SUM(Sales), 2) AS Total_Sales
FROM supply_chain
GROUP BY "Shipping Mode"
ORDER BY Total_Orders DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nSHIPPING MODE ANALYSIS:")
print(result)

# Step 10: Customer Segment Analysis

query = """
SELECT
    "Customer Segment",
    COUNT(*) AS Total_Orders,
    ROUND(SUM(Sales), 2) AS Total_Sales,
    ROUND(SUM("Order Profit Per Order"), 2) AS Total_Profit
FROM supply_chain
GROUP BY "Customer Segment"
ORDER BY Total_Sales DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nCUSTOMER SEGMENT ANALYSIS:")
print(result)


# Step 11: Top 10 Products by Sales

query = """
SELECT
    "Product Name",
    ROUND(SUM(Sales), 2) AS Total_Sales
FROM supply_chain
GROUP BY "Product Name"
ORDER BY Total_Sales DESC
LIMIT 10;
"""

result = pd.read_sql_query(query, conn)

print("\nTOP 10 PRODUCTS BY SALES:")
print(result)


# Step 12: Top 10 Products by Profit

query = """
SELECT
    "Product Name",
    ROUND(SUM("Order Profit Per Order"), 2) AS Total_Profit
FROM supply_chain
GROUP BY "Product Name"
ORDER BY Total_Profit DESC
LIMIT 10;
"""

result = pd.read_sql_query(query, conn)

print("\nTOP 10 PRODUCTS BY PROFIT:")
print(result)


# Step 13: Sales by Region

query = """
SELECT
    "Order Region",
    ROUND(SUM(Sales), 2) AS Total_Sales
FROM supply_chain
GROUP BY "Order Region"
ORDER BY Total_Sales DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nSALES BY REGION:")
print(result)


# Step 14: Sales by State

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    "Order State",
    ROUND(SUM(Sales), 2) AS Total_Sales
FROM supply_chain
GROUP BY "Order State"
ORDER BY Total_Sales DESC
LIMIT 15;
"""

result = pd.read_sql_query(query, conn)

print("\nTOP 15 STATES BY SALES:")
print(result)


# Step 15: Sales by Customer Segment

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    "Customer Segment",
    COUNT(*) AS Total_Orders,
    ROUND(SUM(Sales), 2) AS Total_Sales,
    ROUND(SUM("Order Profit Per Order"), 2) AS Total_Profit
FROM supply_chain
GROUP BY "Customer Segment"
ORDER BY Total_Sales DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nSALES BY CUSTOMER SEGMENT:")
print(result)


# Step 16: Profit by Customer Segment

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    "Customer Segment",
    ROUND(SUM("Order Profit Per Order"), 2) AS Total_Profit
FROM supply_chain
GROUP BY "Customer Segment"
ORDER BY Total_Profit DESC;
"""

result = pd.read_sql_query(query, conn)

print("\nPROFIT BY CUSTOMER SEGMENT:")
print(result)

# Step 17: Late Delivery Risk Analysis

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    Late_delivery_risk,
    COUNT(*) AS Total_Records
FROM supply_chain
GROUP BY Late_delivery_risk
ORDER BY Late_delivery_risk;
"""

result = pd.read_sql_query(query, conn)

print("\nLATE DELIVERY RISK ANALYSIS:")
print(result)

# Step 18: Average Shipping Time Analysis

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    ROUND(AVG("Days for shipping (real)"), 2) AS Avg_Actual_Shipping_Days,
    ROUND(AVG("Days for shipment (scheduled)"), 2) AS Avg_Scheduled_Shipping_Days
FROM supply_chain;
"""

result = pd.read_sql_query(query, conn)

print("\nAVERAGE SHIPPING TIME ANALYSIS:")
print(result)

# Step 19: Overall Supply Chain KPI Summary

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    COUNT(*) AS Total_Records,
    ROUND(SUM(Sales), 2) AS Total_Sales,
    ROUND(SUM("Order Profit Per Order"), 2) AS Total_Profit,
    ROUND(AVG("Days for shipping (real)"), 2) AS Avg_Shipping_Days,
    ROUND(AVG(Late_delivery_risk) * 100, 2) AS Late_Delivery_Risk_Percentage
FROM supply_chain;
"""

result = pd.read_sql_query(query, conn)

print("\nOVERALL SUPPLY CHAIN KPI SUMMARY:")
print(result)

# Step 20: Final Database Verification

conn = sqlite3.connect("sql/supply_chain.db")

query = """
SELECT
    COUNT(*) AS Total_Records,
    COUNT(DISTINCT "Order Id") AS Unique_Orders,
    COUNT(DISTINCT "Product Name") AS Unique_Products,
    COUNT(DISTINCT "Customer Id") AS Unique_Customers
FROM supply_chain;
"""

result = pd.read_sql_query(query, conn)

print("\nFINAL DATABASE VERIFICATION:")
print(result.to_string(index=False))

conn.close()





