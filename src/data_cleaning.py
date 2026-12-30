
import pandas as pd
import numpy as np
from pathlib import Path

# Project location
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset location
file_path = BASE_DIR / "data" / "raw" / "Online Retail.xlsx"

# Output location
output_folder = BASE_DIR / "data" / "processed"
output_folder.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_excel(file_path)

print("Original Dataset")
print(df.head())

# Dataset information
print("\nDataset Information")
print(df.info())

# Missing values
print("\nMissing Values")
print(df.isnull().sum())

# Duplicate records
print("\nDuplicate Records:", df.duplicated().sum())

# Remove duplicate records
df = df.drop_duplicates()

# Convert data types
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)

df["CustomerID"] = pd.to_numeric(
    df["CustomerID"], errors="coerce"
)

# Calculate Revenue
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# Identify cancellations
df["IsCancellation"] = (
    df["InvoiceNo"].astype(str).str.startswith("C")
)

# Identify returns and invalid sales values
df["IsReturnOrNegative"] = (
    (df["Quantity"] < 0) |
    (df["UnitPrice"] < 0)
)

# Save returns and cancellations separately
returns = df[
    df["IsCancellation"] |
    df["IsReturnOrNegative"]
].copy()

returns.to_csv(
    output_folder / "returns_cancellations.csv",
    index=False
)

# Keep valid positive sales
cleaned_df = df[
    (~df["IsCancellation"]) &
    (df["Quantity"] > 0) &
    (df["UnitPrice"] > 0) &
    (df["InvoiceDate"].notna())
].copy()

# Save cleaned transaction data
cleaned_df.to_csv(
    output_folder / "cleaned_retail.csv",
    index=False
)

# Customer-level data
customer_df = cleaned_df[
    cleaned_df["CustomerID"].notna()
].copy()

customer_df["CustomerID"] = (
    customer_df["CustomerID"].astype("int64")
)

customer_df.to_csv(
    output_folder / "customer_transactions.csv",
    index=False
)

print("\nData Cleaning Completed!")

print("Cleaned Dataset:", cleaned_df.shape)
print("Customer Dataset:", customer_df.shape)

print("\nFiles Saved Successfully!")
