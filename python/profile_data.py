from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data/raw/online_retail_ii.xlsx"

sheets = pd.read_excel(DATA_FILE, sheet_name = None)

""" Missing Values per column"""

for name, df in sheets.items():
    print(name , len(df), "Rows")
    print(df.isna().sum())
    print()

""" Duplicates, including duplicates in both the sheets"""

for name, df in sheets.items():
    print(name, "exact duplicate rows: ", df.duplicated().sum())

combined = pd.concat(sheets.values(), ignore_index = True)
print("Combined Rows: ", len(combined))
print("Duplicates in combined: ", combined.duplicated().sum())

""" number of raws from 1st December 2010 to 9th December 2010"""

for name, df in sheets.items():
    overlap = df[(df["InvoiceDate"] >= "2010-12-01") & (df["InvoiceDate"] < "2010-12-10")]
    print(name, "Rows in overlap window:", len(overlap))

"""Cancellation, returns and bad pricing"""

print("Cancellation line (Invoice starting with C): ", combined["Invoice"].str.startswith("C").sum())
print("Negative Quantity lines: ", (combined["Quantity"] < 0).sum())
print("Zero Quantity lines: " , (combined["Quantity"]==0).sum())
print("Zero price lines: ", (combined["Price"] == 0).sum()) 
print("Negative Price lines: ", (combined["Price"] < 0).sum())
print("Price Range: From ", combined["Price"].min(), "to ", combined["Price"].max())
print("Quantity Range: From", combined["Quantity"].min(), "to ", combined["Quantity"].max())

""" cross-check cancellations vs negatives, and look at the extreme rows"""

is_cancel = combined["Invoice"].str.startswith("C", na=False)
is_Negative = combined["Quantity"] < 0

print("Cancel + Negative : ", (is_cancel & is_Negative).sum())
print("Not Cancel + Negative : ", (~is_cancel & is_Negative).sum())
print("Cancel + Not Negative : ", (is_cancel & ~is_Negative).sum())

print(combined.nsmallest(3, "Quantity"))
print(combined.nlargest(3, "Quantity"))
print(combined.nsmallest(3, "Price"))

"""Non Product Stock Codes"""

codes = combined["StockCode"].astype(str)
non_product = combined[~codes.str.contains(r"\d",na=False)]
print("Non product code lines: ",len(non_product))
print(non_product["StockCode"].value_counts())
print(non_product.groupby("StockCode")["Description"].first())