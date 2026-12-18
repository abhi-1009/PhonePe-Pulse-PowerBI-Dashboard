"""
PhonePe Pulse - Step 0: look inside the dataset before loading it.

Usage (VS Code terminal, from the project folder):
    python 00_inspect_dataset.py data

It prints every CSV / Excel file (and every Excel sheet) with its rows,
columns and a 3-row preview, plus which MySQL table the loader will
put it in. If a file shows "UNKNOWN", add it to FILE_TO_TABLE in
02_load_to_mysql.py.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from importlib import import_module

loader = import_module("02_load_to_mysql")


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "data")
    if not folder.exists():
        sys.exit(f"Folder not found: {folder.resolve()}")

    sources = list(loader.iter_sources(folder))
    if not sources:
        sys.exit(f"No .csv / .xlsx / .xls files found under {folder.resolve()}")

    pd.set_option("display.width", 200, "display.max_columns", 20)
    for name, df in sources:
        cols = loader.standardise_columns(df).columns.tolist()
        target = loader.detect_table(name, cols) or "UNKNOWN - add to FILE_TO_TABLE"
        print("=" * 90)
        print(f"FILE : {name}")
        print(f"ROWS : {len(df):,}   ->  will load into: {target}")
        print(f"COLUMNS (original): {list(df.columns)}")
        print(f"COLUMNS (standard): {cols}")
        print(df.head(3).to_string(index=False))
    print("=" * 90)
    print(f"{len(sources)} table(s) found.")


if __name__ == "__main__":
    main()
