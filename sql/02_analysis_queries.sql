-- Step 3b: Cricket questions answered in SQL.
-- Techniques: aggregation, CASE, CTEs, window functions, UNION ALL, joins.
-- Note: player/team ball-by-ball stats filter innings <= 2 so Super Over
-- deliveries don't distort career numbers (official stats exclude them).

-- Q1. Headline KPIs
SELECT
    (SELECT COUNT(*) FROM matches)              AS total_matches,
    (SELECT COUNT(DISTINCT season) FROM matches) AS seasons,
    (SELECT COUNT(*) FROM deliveries WHERE innings <= 2) AS balls_bowled,
    (SELECT SUM(total_runs) FROM deliveries WHERE innings <= 2) AS total_runs,
    (SELECT SUM(is_six) FROM deliveries WHERE innings <= 2) AS total_sixes,
    (SELECT SUM(is_wicket) FROM deliveries WHERE innings <= 2) AS total_wickets;

-- Q2. Who has won the most IPL titles?
SELECT winner AS team, COUNT(*) AS titles
FROM matches
WHERE stage = 'Final'
GROUP BY winner
ORDER BY titles DESC, team;

-- Q3. Most successful teams by win percentage (min 50 matches)
SELECT * FROM team_performance
WHERE matches_played >= 50
ORDER BY win_pct DESC;

-- Q4. How has scoring exploded over the seasons?
SELECT * FROM season_summary ORDER BY season;

-- Q5. Does winning the toss matter? Bat or field first?
SELECT
    toss_decision,
    COUNT(*) AS matches,
    ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END)
          / COUNT(*), 1) AS toss_winner_win_pct
FROM matches
WHERE winner IS NOT NULL
GROUP BY toss_decision;

-- Q6. Bat first vs chase: who wins, season by season?
SELECT
    season,
    COUNT(*) AS matches,
    ROUND(100.0 * SUM(CASE WHEN batting_first = winner THEN 1 ELSE 0 END)
          / COUNT(*), 1) AS bat_first_win_pct
FROM matches
WHERE winner IS NOT NULL
GROUP BY season
ORDER BY season;

-- Q7. Top 10 run scorers of all time, with average and strike rate
WITH batting AS (
    SELECT batter,
           SUM(batter_runs) AS runs,
           SUM(ball_faced)  AS balls,
           SUM(is_six)      AS sixes,
           SUM(is_boundary) AS fours
    FROM deliveries WHERE innings <= 2
    GROUP BY batter
),
dismissals AS (
    SELECT player_dismissed AS batter, COUNT(*) AS outs
    FROM deliveries
    WHERE innings <= 2 AND player_dismissed IS NOT NULL
      AND dismissal_kind != 'retired hurt'
    GROUP BY player_dismissed
)
SELECT b.batter, b.runs, b.balls,
       ROUND(100.0 * b.runs / b.balls, 1) AS strike_rate,
       ROUND(1.0 * b.runs / d.outs, 1)    AS average,
       b.fours, b.sixes
FROM batting b JOIN dismissals d ON d.batter = b.batter
ORDER BY b.runs DESC
LIMIT 10;

-- Q8. Top 10 wicket takers, with economy and bowling strike rate
SELECT
    bowler,
    SUM(bowler_wicket) AS wickets,
    ROUND(SUM(legal_ball) / 6.0, 1) AS overs,
    ROUND(6.0 * SUM(bowler_runs) / SUM(legal_ball), 2) AS economy,
    ROUND(1.0 * SUM(legal_ball) / SUM(bowler_wicket), 1) AS balls_per_wicket
FROM deliveries
WHERE innings <= 2
GROUP BY bowler
ORDER BY wickets DESC
LIMIT 10;

-- Q9. Most destructive batters (strike rate, min 500 balls faced)
SELECT batter, SUM(batter_runs) AS runs, SUM(ball_faced) AS balls,
       ROUND(100.0 * SUM(batter_runs) / SUM(ball_faced), 1) AS strike_rate,
       SUM(is_six) AS sixes
FROM deliveries
WHERE innings <= 2
GROUP BY batter
HAVING SUM(ball_faced) >= 500
ORDER BY strike_rate DESC
LIMIT 10;

-- Q10. Most economical bowlers (min 200 overs)
SELECT bowler, SUM(bowler_wicket) AS wickets,
       ROUND(SUM(legal_ball) / 6.0, 1) AS overs,
       ROUND(6.0 * SUM(bowler_runs) / SUM(legal_ball), 2) AS economy
FROM deliveries
WHERE innings <= 2
GROUP BY bowler
HAVING SUM(legal_ball) >= 1200
ORDER BY economy ASC
LIMIT 10;

-- Q11. Scoring by match phase: Powerplay vs Middle vs Death
SELECT
    phase,
    SUM(legal_ball) AS balls,
    SUM(total_runs) AS runs,
    ROUND(6.0 * SUM(total_runs) / SUM(legal_ball), 2) AS run_rate,
    SUM(is_wicket) AS wickets,
    ROUND(100.0 * SUM(is_dot) / COUNT(*), 1) AS dot_ball_pct,
    SUM(is_six) AS sixes
FROM deliveries
WHERE innings <= 2
GROUP BY phase
ORDER BY CASE phase WHEN 'Powerplay' THEN 1 WHEN 'Middle' THEN 2 ELSE 3 END;

-- Q12. Orange Cap and Purple Cap winners every season (window functions)
WITH season_runs AS (
    SELECT season, batter, SUM(batter_runs) AS runs,
           RANK() OVER (PARTITION BY season ORDER BY SUM(batter_runs) DESC) AS rnk
    FROM deliveries WHERE innings <= 2
    GROUP BY season, batter
),
season_wickets AS (
    SELECT season, bowler, SUM(bowler_wicket) AS wickets,
           RANK() OVER (PARTITION BY season ORDER BY SUM(bowler_wicket) DESC) AS rnk
    FROM deliveries WHERE innings <= 2
    GROUP BY season, bowler
)
SELECT r.season, r.batter AS orange_cap, r.runs,
       w.bowler AS purple_cap, w.wickets
FROM season_runs r
JOIN season_wickets w ON w.season = r.season AND w.rnk = 1
WHERE r.rnk = 1
ORDER BY r.season;

-- Q13. Highest-scoring venues (min 20 matches)
SELECT venue, city, COUNT(*) AS matches,
       ROUND(AVG(innings1_runs), 1) AS avg_first_innings
FROM matches
WHERE innings1_runs IS NOT NULL
GROUP BY venue, city
HAVING COUNT(*) >= 20
ORDER BY avg_first_innings DESC
LIMIT 10;

-- Q14. Most Player of the Match awards
SELECT player_of_match, COUNT(*) AS awards
FROM matches
WHERE player_of_match IS NOT NULL
GROUP BY player_of_match
ORDER BY awards DESC
LIMIT 10;

-- Q15. Biggest wins by runs and by wickets
SELECT season, date, winner, team1, team2, margin_type, margin
FROM matches
WHERE margin_type = 'runs'
ORDER BY margin DESC
LIMIT 5;
