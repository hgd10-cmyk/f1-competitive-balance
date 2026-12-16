"""Check the Step 6 output. Run after src/metrics.py:  python src/check_metrics.py

Each line prints PASS or FAIL with a hint. It checks the shape and sanity of
your numbers, not the exact values, so it doesn't give the answers away.
"""
from pathlib import Path

import pandas as pd

OUT = Path("data/processed")
failures = 0


def check(ok, label, hint=""):
    global failures
    print(("PASS  " if ok else "FAIL  ") + label + ("" if ok else f"\n      hint: {hint}"))
    failures += not ok


# 1. The files exist
sm_path, cs_path = OUT / "season_metrics.csv", OUT / "constructor_share.csv"
check(sm_path.exists(), "season_metrics.csv exists", "run python src\\metrics.py first")
check(cs_path.exists(), "constructor_share.csv exists", "the last lines of metrics.py write it")
if not (sm_path.exists() and cs_path.exists()):
    raise SystemExit(1)
sm = pd.read_csv(sm_path)
cs = pd.read_csv(cs_path)

# 2. One row per season, 1950 to 2026
years = sorted(sm["year"])
check(years == list(range(1950, 2027)), "one row per season, 1950-2026",
      f"got {len(years)} rows, {years[0]}-{years[-1]}; check the GROUP BY year in m_winners")

# 3. Every expected column is there
expected = ["year", "races", "distinct_driver_winners", "distinct_team_winners", "hhi",
            "hhi_norm", "leader_share", "n_teams", "title_margin",
            "quali_spread_pct", "rank_persistence"]
missing = [c for c in expected if c not in sm.columns]
check(not missing, "all metric columns present", f"missing: {missing}")
if missing:
    raise SystemExit(1)

# 4. Team metrics start in 1958, when the constructors' title began
check(sm.loc[sm.year < 1958, "hhi"].isna().all() and sm.loc[sm.year >= 1958, "hhi"].notna().all(),
      "HHI is blank before 1958 and filled from 1958 on",
      "constructor_share should filter WHERE year >= 1958")

# 5. Values sit in sensible ranges
team = sm[sm.year >= 1958]
check(team["hhi_norm"].between(0, 1).all(), "normalized HHI is between 0 and 1",
      "check the (SUM(s^2) - 1/N) / (1 - 1/N) formula")
check((team["hhi"] >= team["hhi_norm"]).all(), "raw HHI is never below normalized HHI",
      "you may have swapped hhi and hhi_norm")
check(team["leader_share"].between(0, 1).all() and (team["leader_share"] > 1 / team["n_teams"]).all(),
      "leader's share is between 1/N and 1", "leader_share should be MAX(share)")
check(sm["title_margin"].between(0, 1).all(), "title margin is between 0 and 1",
      "it's (champion - runner-up) / champion, from driver_final")
check((sm["distinct_driver_winners"] >= sm["distinct_team_winners"]).all()
      and (sm["distinct_driver_winners"] <= sm["races"] + 1).all(),
      "winner counts are plausible (drivers >= teams, about one per race at most)",
      "count only position_order = 1, with COUNT(DISTINCT ...)")

# 6. Shares add up to 1 within each season
sums = cs.groupby("year")["share"].sum()
check(((sums - 1).abs() < 1e-9).all(), "team shares add up to 1 in every season",
      "share should divide by SUM(points) OVER (PARTITION BY year)")

# 7. Qualifying spread: only in years with qualifying data (1994 on), small positive %
q = sm.dropna(subset=["quali_spread_pct"])
check(len(q) > 0 and q["year"].min() >= 1994 and q["quali_spread_pct"].between(0, 20).all(),
      "qualifying spread is a % gap from 1994 on",
      "a value over 20% usually means a time like '1:23.456' was parsed wrongly")

# 8. Rank persistence: a correlation, starting 1959
r = sm.dropna(subset=["rank_persistence"])
check(len(r) > 0 and r["year"].min() >= 1959 and r["rank_persistence"].between(-1, 1).all(),
      "rank persistence is between -1 and 1, from 1959 on",
      "it's spearmanr(last season's positions, this season's)")

# 9. The Renault fix (Renault and Toleman were both racing in 1981-85)
src =Path("src/metrics.py").read_text(encoding="utf-8") if Path("src/metrics.py").exists() else ""
check("renault_works" in src,
      "metrics.py separates the 1977-85 Renault works team",
      "add the renault_works line after the lineage fillna (see notes.md)")

print()
print("All checks passed. Step 6 output looks right." if failures == 0
      else f"{failures} check(s) failed. Fix those, rerun metrics.py, then run this again.")
