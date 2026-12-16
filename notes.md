# Cleaning decisions

## Shared drives (1950s)

Three races are credited to two winners, because drivers shared a car mid-race:

| Season | Race | Winners | Team |
|---|---|---|---|
| 1951 | French GP | Fagioli, Fangio | Alfa Romeo |
| 1956 | Argentine GP | Musso, Fangio | Ferrari |
| 1957 | British GP | Brooks, Moss | Vanwall |

**Decision:** count both drivers as winners, matching the official record. Each shared win has one team, so team-level winner counts are unaffected.

## Team lineage (`data/lineage.csv`)

Maps every name a team has raced under to one label, used only for rank persistence (Step 6). The current teams that never changed name (Ferrari, McLaren, Williams, Haas, Cadillac) map to themselves; any other team not in the file is its own lineage.

- enstone: Toleman → Benetton → Renault → Lotus F1 → Renault → Alpine
- silverstone: Jordan → Midland/Spyker → Force India → Racing Point → Aston Martin
- milton_keynes: Stewart → Jaguar → Red Bull
- faenza: Minardi → Toro Rosso → AlphaTauri → RB
- hinwil: Sauber → BMW Sauber → Sauber → Alfa Romeo → Sauber → Audi
- brackley: Tyrrell → BAR → Honda → Brawn → Mercedes
- leafield: Arrows/Footwork; banbury: Virgin → Marussia → Manor; hingham: Lotus Racing → Caterham; magny_cours: Ligier → Prost

1960s chassis-engine entries (e.g. `lotus-climax`, `cooper-maserati`) are left separate: they were scored as separate entrants, and several raced in the same season.

**Known overlap to handle in Step 6:** the ref `renault` covers both the 1977–85 Renault works team and the later Enstone team. In 1981–85 both Renault and Toleman exist, so treat `renault` before 1986 as its own lineage (`renault_works`). The old works teams under `alfa`, `honda` and `aston_martin` share a ref with later teams too, but they never race in adjacent seasons to them, so no false links come out of it.

## What each metric measures

- **HHI (normalized):** how concentrated the season's points were among the teams, from 0 (every team scored equally) to 1 (one team scored everything); lower means more competitive.
- **Leader's share:** the fraction of all points scored by the top team; lower means the champion team was less dominant.
- **Distinct race winners:** how many different drivers (and teams) won at least one race; more winners means success was more spread out.
- **Title margin:** how far the champion finished ahead of the runner-up, as a share of the champion's points; smaller means a closer title fight.
- **Qualifying spread:** in a typical qualifying session, how far (in %) the slowest team's best lap was behind the fastest; smaller means the cars were closer in raw speed.
- **Rank persistence:** how closely the constructors' order matched the previous season's, from -1 (completely reversed) to 1 (identical); lower means the order got shaken up more.
What each one means:

HHI comes from economics: regulators use it to measure whether a few companies dominate a market. Here the “market” is championship points. “Normalized” means it’s adjusted for how many teams there are, so a season with 18 teams and one with 10 can be compared fairly.
Leader’s share is the simplest one. In 1988 McLaren scored 50% of all points, while in 2026 Mercedes scored 29%.
Distinct winners captures excitement that HHI can miss. A season can have points spread fairly evenly but still have one team winning every race, as in 2023.
Title margin measures only the championship fight at the very top. 2025 (0.5%) was a thriller; 2023 (50%) was decided early.
Qualifying spread is the only metric about pure speed rather than results. It uses the median session so that one rainy qualifying doesn’t skew the season.
Rank persistence answers your third research question: do rule changes reshuffle the order? A score of 0.95 means nearly the same order as last year; 0.65 (2026) means a real shake-up.
Notice that every metric reads the same way: a lower number means more competitive. That makes your charts and findings easier to explain later.