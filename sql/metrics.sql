-- Each team's share of all points scored that season.
-- The constructors' championship began in 1958.
DROP TABLE IF EXISTS constructor_share;
CREATE TABLE constructor_share AS
SELECT year, constructor_ref, constructor_name, points,
       1.0 * points / SUM(points) OVER (PARTITION BY year) AS share,
       COUNT(*) OVER (PARTITION BY year) AS n_teams
FROM constructor_final
WHERE year >= 1958;

-- Concentration: HHI, normalized HHI (0 = all equal, 1 = one team
-- takes everything), and the leading team's share.
DROP TABLE IF EXISTS m_concentration;
CREATE TABLE m_concentration AS
SELECT year,
       SUM(share * share) AS hhi,
       (SUM(share * share) - 1.0 / MAX(n_teams)) / (1 - 1.0 / MAX(n_teams)) AS hhi_norm,
       MAX(share) AS leader_share,
       MAX(n_teams) AS n_teams
FROM constructor_share
GROUP BY year;

-- How many different drivers and teams won a race.
DROP TABLE IF EXISTS m_winners;
CREATE TABLE m_winners AS
SELECT year,
       COUNT(DISTINCT round) AS races,
       COUNT(DISTINCT CASE WHEN position_order = 1 THEN driver_ref END) AS distinct_driver_winners,
       COUNT(DISTINCT CASE WHEN position_order = 1 THEN constructor_ref END) AS distinct_team_winners
FROM race_results
GROUP BY year;

-- How close the drivers' title fight was, as a share of the champion's points.
DROP TABLE IF EXISTS m_title;
CREATE TABLE m_title AS
SELECT year,
       1.0 * (MAX(CASE WHEN position = 1 THEN points END)
              - MAX(CASE WHEN position = 2 THEN points END))
           / MAX(CASE WHEN position = 1 THEN points END) AS title_margin
FROM driver_final
GROUP BY year;

-- Every qualifying lap (Q1, Q2, Q3) in seconds, one row each.
-- '1:23.456' becomes 83.456.
DROP TABLE IF EXISTS quali_laps;
CREATE TABLE quali_laps AS
SELECT year, round, constructor_ref,
       CAST(substr(t, 1, instr(t, ':') - 1) AS REAL) * 60
         + CAST(substr(t, instr(t, ':') + 1) AS REAL) AS seconds
FROM (
    SELECT year, round, constructor_ref, q1 AS t FROM qualifying
    UNION ALL SELECT year, round, constructor_ref, q2 FROM qualifying
    UNION ALL SELECT year, round, constructor_ref, q3 FROM qualifying
)
WHERE t LIKE '%:%';

-- Qualifying spread per session: how far (in %) the slowest team's
-- best lap was behind pole.
DROP TABLE IF EXISTS quali_session_spread;
CREATE TABLE quali_session_spread AS
WITH team_best AS (
    SELECT year, round, constructor_ref, MIN(seconds) AS best
    FROM quali_laps
    GROUP BY year, round, constructor_ref
),
gaps AS (
    SELECT year, round,
           100 * (best / MIN(best) OVER (PARTITION BY year, round) - 1) AS gap_pct
    FROM team_best
)
SELECT year, round, MAX(gap_pct) AS spread_pct
FROM gaps
GROUP BY year, round;

-- Everything except qualifying spread and rank persistence, one row per season.
DROP TABLE IF EXISTS season_metrics;
CREATE TABLE season_metrics AS
SELECT w.year, w.races, w.distinct_driver_winners, w.distinct_team_winners,
       c.hhi, c.hhi_norm, c.leader_share, c.n_teams, t.title_margin
FROM m_winners w
LEFT JOIN m_concentration c ON c.year = w.year
LEFT JOIN m_title t ON t.year = w.year
ORDER BY w.year;


