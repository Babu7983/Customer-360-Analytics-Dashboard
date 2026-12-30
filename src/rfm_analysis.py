
import pandas as pd
import numpy as np
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset path
file_path = (
    BASE_DIR / "data" / "processed"
    / "customer_transactions.csv"
)

# Output folder
output_folder = BASE_DIR / "data" / "processed"

# Load dataset
df = pd.read_csv(file_path)

# Convert date column
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

print("Dataset Loaded Successfully!")
print("Total Transactions:", len(df))

# Reference date
reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

print("Reference Date:", reference_date)

# Calculate RFM
rfm = df.groupby("CustomerID").agg({

    "InvoiceDate": "max",

    "InvoiceNo": "nunique",

    "Revenue": "sum"

}).reset_index()

# Rename columns
rfm.rename(columns={

    "InvoiceDate": "LastPurchaseDate",

    "InvoiceNo": "Frequency",

    "Revenue": "Monetary"

}, inplace=True)

# Calculate Recency
rfm["Recency"] = (
    reference_date - rfm["LastPurchaseDate"]
).dt.days

# Round Monetary values
rfm["Monetary"] = rfm["Monetary"].round(2)

# Calculate RFM Scores
# Recency: Lower days = Better score
rfm["R_Score"] = pd.qcut(
    rfm["Recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

# Frequency: Higher orders = Better score
rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Monetary: Higher spending = Better score
rfm["M_Score"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Combine RFM Scores
rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str) +
    rfm["F_Score"].astype(str) +
    rfm["M_Score"].astype(str)
)

# Customer Segmentation
def customer_segment(row):

    r = row["R_Score"]
    f = row["F_Score"]
    m = row["M_Score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r >= 3 and f >= 4:
        return "Loyal Customers"

    elif r >= 4 and f <= 2:
        return "New / Potential Loyalists"

    elif r <= 2 and f >= 3:
        return "At Risk"

    elif r == 1 and f <= 2:
        return "Lost Customers"

    else:
        return "Needs Attention"


rfm["Segment"] = rfm.apply(
    customer_segment,
    axis=1
)

# Save RFM results
output_file = output_folder / "customer_rfm.csv"

rfm.to_csv(output_file, index=False)

# Display results
print("\nRFM Analysis Completed!")

print("\nFirst 10 Customers:")
print(rfm.head(10))

print("\nCustomer Segment Summary:")
print(rfm["Segment"].value_counts())

print("\nRFM Dataset Saved Successfully!")
print("File Location:", output_file)
