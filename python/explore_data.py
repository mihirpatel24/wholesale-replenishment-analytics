from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "online_retail_II.xlsx"

excel = pd.ExcelFile(DATA_FILE)

print("Sheet names:", excel.sheet_names)

sheets = pd.read_excel(DATA_FILE, sheet_name=None)

total_rows = 0

for name, df in sheets.items():
    print(name, df.shape)
    total_rows += len(df)

print("Total Rows:", total_rows)

df = sheets["Year 2009-2010"]

print("Columns:", df.columns.tolist())
print(df.dtypes)
print(df.head())
print(df.tail())

for name, df in sheets.items():
    print(name)
    print("Invoices: ", df["Invoice"].nunique())
    print("StockCodes: ", df["StockCode"].nunique())
    print("Customers: ", df["Customer ID"].nunique())
    print("Countries: ", df["Country"].nunique())
    print("Dates: ", df["InvoiceDate"].min(), "To ", df["InvoiceDate"].max())
