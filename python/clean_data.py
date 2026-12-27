from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT/"data/raw/online_retail_II.xlsx"

sheets = pd.read_excel(DATA_FILE, sheet_name = None)

df = pd.concat(sheets.values(), ignore_index=True)
print("Rows loaded: ", len(df))

df["StockCode"] = df["StockCode"].astype(str).str.strip().str.upper()
df["Invoice"] = df["Invoice"].astype(str).str.strip().str.upper()

before = len(df)
df = df.drop_duplicates()
print("Duplicates dropped: ", before-len(df))
print("Rows remaining: ", len(df))

print(df.columns.tolist())

""" Label every line """

is_accounting = df["Invoice"].str.startswith("A")
is_cancellation = df["Invoice"].str.startswith("C")
is_non_product = ~df["StockCode"].str.contains(r"\d", na=False)
is_adjustment = df["Quantity"]<0

df["line_type"] = np.select(
    [is_accounting, is_cancellation, is_non_product, is_adjustment],
    ["accounting","cancellation","non_product","adjustment"],
    default = "sale"
)

df["has_customer"] = df["Customer ID"].notna()
df["is_zero_price"] = df["Price"] == 0
df["REVENUE"] = df["Quantity"] * df["Price"]

print(df["line_type"].value_counts())
print("Missing Customers: ", (~df["has_customer"]).sum())
print("Zero price: ", df["is_zero_price"].sum())

"""rename columns, save as parquet, verify reload"""

df = df.rename(columns={
    "Invoice" : "invoice",
    "StockCode" : "stock_code",
    "Description" : "description",
    "Quantity" : "quantity",
    "InvoiceDate" : "invoice_date",
    "Price" : "price",
    "Customer ID" : "customer_id",
    "Country" : "country"
})

df["description"] = df["description"].astype("string")
df["country"] = df["country"].astype("string")

out_path = ROOT / "data/processed/invoice_lines_clean.parquet"
df.to_parquet(out_path, index = False)
print("Saved: ", out_path)

check = pd.read_parquet(out_path)
print("Shape: ",check.shape)
print(check['line_type'].value_counts())