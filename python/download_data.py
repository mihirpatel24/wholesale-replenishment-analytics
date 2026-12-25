"""download the UCI Online Retail II dataset into data/raw."""

import hashlib
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RAW_DIR = Path("data/raw")
ZIP_PATH = RAW_DIR / "online_retail_ii.zip"

def main():

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    if ZIP_PATH.exists():
        print(f"Already downloaded: {ZIP_PATH}.")
    else:
        print(f"Downloading from {URL} ...")
        urllib.request.urlretrieve(URL, ZIP_PATH)
        print("Download complete.")

    size_mb = ZIP_PATH.stat().st_size / 1_000_000
    print(f"Zip size: {size_mb:.1f} MB")

    checksum = hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest()
    print(f"SHA-256 : {checksum}")

    with zipfile.ZipFile(ZIP_PATH) as zf:
        zf.extractall(RAW_DIR)
        print("Extracted:", zf.namelist())

if __name__ == "__main__":
        main()