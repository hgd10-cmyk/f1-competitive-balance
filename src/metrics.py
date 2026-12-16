"""Compute season metrics and export them for analysis and the dashboard."""
import sqlite3
from pathlib import Path

import pandas as pd
from scipy.stats import spearmanr

con = sqlite3.connect("data/f1.db")

# 1. Run every statement in metrics.sql
con.executescript(Path("sql/metrics.sql").read_text())

# 2. Qualifying spread: the median session in each season (resists wet sessions)
spread = pd.read_sql("SELECT * FROM quali_session_spread", con)
quali = (spread.groupby("year")["spread_pct"].median()
         .rename("quali_spread_pct").reset_index())

# 3. Rank persistence: does this season's order match last season's?
cf = pd.read_sql("SELECT year, constructor_ref, position FROM constructor_final", con)
lineage = pd.read_csv("data/lineage.csv")
cf = cf.merge(lineage, on="constructor_ref", how="left")
cf["lineage"] = cf["lineage"].fillna(cf["constructor_ref"])
# The 1977-85 Renault works team is not the later Enstone team (it raced alongside Toleman)
cf.loc[(cf.constructor_ref == "renault") & (cf.year < 1986), "lineage"] = "renault_works"
wide = cf.pivot_table(index="lineage", columns="year", values="position")

rows = []
for year in wide.columns[1:]:
    pair = wide[[year - 1, year]].dropna()
    if len(pair) >= 5:  # too few teams makes the correlation meaningless
        rows.append({"year": year, "rank_persistence": spearmanr(pair[year - 1], pair[year])[0]})
rank = pd.DataFrame(rows)

# 4. Export
out = Path("data/processed")
sm = (pd.read_sql("SELECT * FROM season_metrics", con)
      .merge(quali, on="year", how="left")
      .merge(rank, on="year", how="left"))
sm.to_csv(out / "season_metrics.csv", index=False)
pd.read_sql("SELECT * FROM constructor_share", con).to_csv(out / "constructor_share.csv", index=False)
print(sm.tail(10).round(3))
con.close()
