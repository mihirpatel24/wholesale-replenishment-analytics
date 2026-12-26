from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "raw" / "online_retail_II.xlsx"

excel = pd.ExcelFile(DATA_FILE)


print("Sheet names:", excel.sheet_names)