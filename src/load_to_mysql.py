import pandas as pd
import mysql.connector
from pathlib import Path

# Project folder path
BASE_DIR = Path(__file__).resolve().parent.parent

# CSV file paths
transactions_file = BASE_DIR / "data" / "processed" / "customer_transactions.csv"
rfm_file = BASE_DIR / "data" / "processed" / "customer_rfm.csv"

# Read CSV files
transactions = pd.read_csv(transactions_file)
rfm = pd.read_csv(rfm_file)

# MySQL Connection
connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="customer_360"
)

cursor = connection.cursor()

# Import Online Retail Data
cursor.execute("TRUNCATE TABLE online_retail")

online_columns = [
    "InvoiceNo", "StockCode", "Description", "Quantity",
    "InvoiceDate", "UnitPrice", "CustomerID", "Country",
    "Revenue", "IsCancellation", "IsReturnOrNegative"
]

online_data = transactions[online_columns].copy()

online_data["InvoiceDate"] = pd.to_datetime(
    online_data["InvoiceDate"], errors="coerce"
)

online_data = online_data.where(pd.notna(online_data), None)

online_query = """
INSERT INTO online_retail (
    InvoiceNo, StockCode, Description, Quantity,
    InvoiceDate, UnitPrice, CustomerID, Country,
    Revenue, IsCancellation, IsReturnOrNegative
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

cursor.executemany(
    online_query,
    list(online_data.itertuples(index=False, name=None))
)

# Import Customer RFM Data
cursor.execute("TRUNCATE TABLE customer_rfm")

rfm_columns = [
    "CustomerID", "LastPurchaseDate", "Frequency", "Monetary",
    "Recency", "R_Score", "F_Score", "M_Score",
    "RFM_Score", "Segment"
]

rfm_data = rfm[rfm_columns].copy()

rfm_data["LastPurchaseDate"] = pd.to_datetime(
    rfm_data["LastPurchaseDate"], errors="coerce"
).dt.date

rfm_data = rfm_data.where(pd.notna(rfm_data), None)

rfm_query = """
INSERT INTO customer_rfm (
    CustomerID, LastPurchaseDate, Frequency, Monetary,
    Recency, R_Score, F_Score, M_Score, RFM_Score, Segment
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

cursor.executemany(
    rfm_query,
    list(rfm_data.itertuples(index=False, name=None))
)

# Save changes
connection.commit()

print("Online Retail Records:", len(online_data))
print("Customer RFM Records:", len(rfm_data))
print("Data Imported Successfully!")

cursor.close()
connection.close()

