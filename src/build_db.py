"""Build data/f1.db from the Kaggle CSVs plus recent Jolpica pulls."""
import sqlite3
from pathlib import Path

import pandas as pd

RAW = "data/raw/kaggle"
JOL = "data/raw/jolpica_"
con = sqlite3.connect("data/f1.db")

# 1. Load the raw CSVs as tables: k_ for Kaggle, j_ for Jolpica
for name in ["results", "races", "drivers", "constructors", "status",
             "constructor_standings", "driver_standings", "qualifying"]:
    # Kaggle writes missing values as \N
    df = pd.read_csv(f"{RAW}/{name}.csv", na_values=[r"\N"], low_memory=False)
    df.to_sql(f"k_{name}", con, if_exists="replace", index=False)

for name in ["results", "constructor_final", "driver_final", "qualifying"]:
    df = pd.read_csv(f"{JOL}{name}.csv")
    df.to_sql(f"j_{name}", con, if_exists="replace", index=False)

# 2. Build the clean tables with SQL
con.executescript(Path("sql/build.sql").read_text())
con.commit()

# 3. Print a summary
for table in ["race_results", "constructor_final", "driver_final", "qualifying"]:
    n, lo, hi = con.execute(f"SELECT COUNT(*), MIN(year), MAX(year) FROM {table}").fetchone()
    print(f"{table}: {n} rows, {lo}-{hi}")

con.close()
