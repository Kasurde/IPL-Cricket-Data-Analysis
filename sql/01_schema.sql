-- Step 3a: Database schema (SQLite).
-- Two tables mirror the two grains of cricket data:
--   matches     = one row per match
--   deliveries  = one row per ball bowled
-- Join them on match_id to answer questions neither table can alone.

DROP TABLE IF EXISTS deliveries;
DROP TABLE IF EXISTS matches;

CREATE TABLE matches (
    match_id          TEXT PRIMARY KEY,
    season            INTEGER,
    date              DATE,
    city              TEXT,
    venue             TEXT,
    stage             TEXT,
    team1             TEXT,
    team2             TEXT,
    toss_winner       TEXT,
    toss_decision     TEXT,
    batting_first     TEXT,
    winner            TEXT,
    result            TEXT,
    margin_type       TEXT,
    margin            REAL,
    method            TEXT,
    player_of_match   TEXT,
    innings1_runs     INTEGER,
    innings1_wickets  INTEGER,
    innings2_runs     INTEGER,
    innings2_wickets  INTEGER
);

CREATE TABLE deliveries (
    match_id         TEXT,
    season           INTEGER,
    date             DATE,
    innings          INTEGER,
    batting_team     TEXT,
    bowling_team     TEXT,
    over_number      INTEGER,
    ball_in_over     INTEGER,
    phase            TEXT,
    batter           TEXT,
    bowler           TEXT,
    non_striker      TEXT,
    batter_runs      INTEGER,
    extras_runs      INTEGER,
    total_runs       INTEGER,
    extra_type       TEXT,
    is_wicket        INTEGER,
    dismissal_kind   TEXT,
    player_dismissed TEXT,
    bowler_wicket    INTEGER,
    is_boundary      INTEGER,
    is_six           INTEGER,
    is_dot           INTEGER,
    legal_ball       INTEGER,
    ball_faced       INTEGER,
    bowler_runs      INTEGER
);

CREATE INDEX idx_deliveries_match   ON deliveries(match_id);
CREATE INDEX idx_deliveries_batter  ON deliveries(batter);
CREATE INDEX idx_deliveries_bowler  ON deliveries(bowler);
CREATE INDEX idx_deliveries_season  ON deliveries(season);
CREATE INDEX idx_matches_season     ON matches(season);
CREATE INDEX idx_matches_winner     ON matches(winner);

-- Season scoring summary (Super Overs excluded: innings > 2)
DROP VIEW IF EXISTS season_summary;
CREATE VIEW season_summary AS
SELECT
    d.season,
    COUNT(DISTINCT d.match_id)                       AS matches,
    SUM(d.total_runs)                                AS total_runs,
    ROUND(6.0 * SUM(d.total_runs) / SUM(d.legal_ball), 2) AS run_rate,
    SUM(d.is_six)                                    AS sixes,
    ROUND(1.0 * SUM(d.is_six) / COUNT(DISTINCT d.match_id), 1) AS sixes_per_match,
    (SELECT ROUND(AVG(innings1_runs), 1) FROM matches m
      WHERE m.season = d.season)                     AS avg_first_innings
FROM deliveries d
WHERE d.innings <= 2
GROUP BY d.season;

-- Team wins / win % (no-result matches excluded from the denominator)
DROP VIEW IF EXISTS team_performance;
CREATE VIEW team_performance AS
WITH appearances AS (
    SELECT team1 AS team, winner FROM matches WHERE winner IS NOT NULL
    UNION ALL
    SELECT team2 AS team, winner FROM matches WHERE winner IS NOT NULL
)
SELECT
    team,
    COUNT(*)                                        AS matches_played,
    SUM(CASE WHEN winner = team THEN 1 ELSE 0 END)  AS wins,
    ROUND(100.0 * SUM(CASE WHEN winner = team THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                    AS win_pct
FROM appearances
GROUP BY team;
