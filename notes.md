# Cleaning decisions

## Shared drives (1950s)

Three races are credited to two winners, because drivers shared a car mid-race:

| Season | Race | Winners | Team |
|---|---|---|---|
| 1951 | French GP | Fagioli, Fangio | Alfa Romeo |
| 1956 | Argentine GP | Musso, Fangio | Ferrari |
| 1957 | British GP | Brooks, Moss | Vanwall |

**Decision (proposed, confirm):** count both drivers as winners, matching the official record. Each shared win has one team, so team-level winner counts are unaffected.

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
