from pathlib import Path

import pandas as pd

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