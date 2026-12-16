"""Pull recent seasons from the Jolpica-F1 API and save them as CSVs."""
import json
import time
from pathlib import Path

import pandas as pd
import requests

BASE = "https://api.jolpi.ca/ergast/f1"
CACHE = Path("data/raw/jolpica_cache")
OUT = "data/raw/jolpica_"
CURRENT_SEASON = 2026
CACHE.mkdir(parents=True, exist_ok=True)


def get(path, cache=True):
    """Fetch one endpoint, saving it to disk so it is only downloaded once."""
    f = CACHE / (path.replace("/", "_") + ".json")
    if cache and f.exists():
        return json.loads(f.read_text())
    for attempt in range(6):
        r = requests.get(f"{BASE}/{path}.json", params={"limit": 100}, timeout=30)
        if r.status_code != 429:
            break
        # Rate-limited: wait (as long as the server asks, if it says) and retry
        wait = int(r.headers.get("Retry-After", 0)) or 30 * (attempt + 1)
        print(f"  rate-limited, waiting {wait}s")
        time.sleep(wait)
    r.raise_for_status()
    data = r.json()
    time.sleep(1)  # stay well under the rate limit
    if cache and int(data["MRData"]["total"]) > 0:  # never cache races not yet run
        f.write_text(json.dumps(data))
    return data


def schedule(year):
    return get(f"{year}")["MRData"]["RaceTable"]["Races"]


def pull_results(year):
    rows = []
    for race in schedule(year):
        rnd = int(race["round"])
        races = get(f"{year}/{rnd}/results")["MRData"]["RaceTable"]["Races"]
        if not races:
            continue  # race hasn't happened yet
        for res in races[0]["Results"]:
            rows.append({
                "year": year,
                "round": rnd,
                "race_name": race["raceName"],
                "driver_ref": res["Driver"]["driverId"],
                "constructor_ref": res["Constructor"]["constructorId"],
                "constructor_name": res["Constructor"]["name"],
                "grid": int(res["grid"]),
                "position_order": int(res["position"]),
                "points": float(res["points"]),
                "status": res["status"],
            })
    return rows


def pull_qualifying(year):
    rows = []
    for race in schedule(year):
        rnd = int(race["round"])
        races = get(f"{year}/{rnd}/qualifying")["MRData"]["RaceTable"]["Races"]
        if not races:
            continue
        for q in races[0]["QualifyingResults"]:
            rows.append({
                "year": year,
                "round": rnd,
                "driver_ref": q["Driver"]["driverId"],
                "constructor_ref": q["Constructor"]["constructorId"],
                "q1": q.get("Q1"),
                "q2": q.get("Q2"),
                "q3": q.get("Q3"),
            })
    return rows


def pull_standings(year):
    """Final standings (or latest, for a season still running)."""
    live = year == CURRENT_SEASON  # don't cache standings that will change
    cons, drivers = [], []
    cl = get(f"{year}/constructorStandings", cache=not live)
    for lst in cl["MRData"]["StandingsTable"]["StandingsLists"]:
        for s in lst["ConstructorStandings"]:
            cons.append({
                "year": year,
                "constructor_ref": s["Constructor"]["constructorId"],
                "constructor_name": s["Constructor"]["name"],
                "points": float(s["points"]),
                "position": int(s["position"]) if "position" in s else None,
                "wins": int(s["wins"]),
            })
    dl = get(f"{year}/driverStandings", cache=not live)
    for lst in dl["MRData"]["StandingsTable"]["StandingsLists"]:
        for s in lst["DriverStandings"]:
            drivers.append({
                "year": year,
                "driver_ref": s["Driver"]["driverId"],
                "points": float(s["points"]),
                "position": int(s["position"]) if "position" in s else None,
                "wins": int(s["wins"]),
            })
    return cons, drivers


if __name__ == "__main__":
    first = int(pd.read_csv("data/raw/kaggle/races.csv")["year"].max())
    results, quali, cons, drivers = [], [], [], []
    for year in range(first, CURRENT_SEASON + 1):
        print("Pulling", year)
        results += pull_results(year)
        quali += pull_qualifying(year)
        c, d = pull_standings(year)
        cons += c
        drivers += d
    pd.DataFrame(results).to_csv(OUT + "results.csv", index=False)
    pd.DataFrame(quali).to_csv(OUT + "qualifying.csv", index=False)
    pd.DataFrame(cons).to_csv(OUT + "constructor_final.csv", index=False)
    pd.DataFrame(drivers).to_csv(OUT + "driver_final.csv", index=False)
    print("Done:", len(results), "result rows")
