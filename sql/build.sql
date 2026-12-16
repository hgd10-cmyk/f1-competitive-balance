-- 1. Race results: one row per driver per race
DROP TABLE IF EXISTS race_results;
CREATE TABLE race_results AS
SELECT ra.year, ra.round, ra.name AS race_name,
       d.driverRef AS driver_ref,
       c.constructorRef AS constructor_ref, c.name AS constructor_name,
       r.grid, r.positionOrder AS position_order, r.points, s.status
FROM k_results r
JOIN k_races ra ON ra.raceId = r.raceId
JOIN k_drivers d ON d.driverId = r.driverId
JOIN k_constructors c ON c.constructorId = r.constructorId
JOIN k_status s ON s.statusId = r.statusId;

-- 2. Final constructor standings: keep only each season's last round
DROP TABLE IF EXISTS constructor_final;
CREATE TABLE constructor_final AS
WITH s AS (
    SELECT ra.year, ra.round,
           c.constructorRef AS constructor_ref, c.name AS constructor_name,
           cs.points, cs.position, cs.wins,
           MAX(ra.round) OVER (PARTITION BY ra.year) AS last_round
    FROM k_constructor_standings cs
    JOIN k_races ra ON ra.raceId = cs.raceId
    JOIN k_constructors c ON c.constructorId = cs.constructorId
)
SELECT year, constructor_ref, constructor_name, points, position, wins
FROM s
WHERE round = last_round;

-- 3. Final driver standings, same approach
DROP TABLE IF EXISTS driver_final;
CREATE TABLE driver_final AS
WITH s AS (
    SELECT ra.year, ra.round, d.driverRef AS driver_ref,
           ds.points, ds.position, ds.wins,
           MAX(ra.round) OVER (PARTITION BY ra.year) AS last_round
    FROM k_driver_standings ds
    JOIN k_races ra ON ra.raceId = ds.raceId
    JOIN k_drivers d ON d.driverId = ds.driverId
)
SELECT year, driver_ref, points, position, wins
FROM s
WHERE round = last_round;

-- 4. Qualifying times
DROP TABLE IF EXISTS qualifying;
CREATE TABLE qualifying AS
SELECT ra.year, ra.round, d.driverRef AS driver_ref,
       c.constructorRef AS constructor_ref, q.q1, q.q2, q.q3
FROM k_qualifying q
JOIN k_races ra ON ra.raceId = q.raceId
JOIN k_drivers d ON d.driverId = q.driverId
JOIN k_constructors c ON c.constructorId = q.constructorId;

-- 5. Swap in the Jolpica pull for recent seasons
DELETE FROM race_results WHERE year >= (SELECT MIN(year) FROM j_results);
DELETE FROM constructor_final WHERE year >= (SELECT MIN(year) FROM j_results);
DELETE FROM driver_final WHERE year >= (SELECT MIN(year) FROM j_results);
DELETE FROM qualifying WHERE year >= (SELECT MIN(year) FROM j_results);

INSERT INTO race_results
SELECT year, round, race_name, driver_ref, constructor_ref, constructor_name,
       grid, position_order, points, status
FROM j_results;

INSERT INTO constructor_final
SELECT year, constructor_ref, constructor_name, points, position, wins
FROM j_constructor_final;

INSERT INTO driver_final
SELECT year, driver_ref, points, position, wins
FROM j_driver_final;

INSERT INTO qualifying
SELECT year, round, driver_ref, constructor_ref, q1, q2, q3
FROM j_qualifying;

-- 6. Cleaning: the Indianapolis 500 counted toward the championship
-- from 1950 to 1960, but almost no F1 regulars entered it. Drop it.
DELETE FROM race_results WHERE race_name = 'Indianapolis 500';
