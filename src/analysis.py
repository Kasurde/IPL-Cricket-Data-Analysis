"""
Step 4: Run the SQL analysis from Python and export results.

Outputs (in outputs/): one CSV per question, plus insights.md with the
headline findings computed from the data (so the numbers in the README
can never drift from the analysis).
"""

import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "ipl.db"
OUT = ROOT / "outputs"

QUERIES = {
    "kpi_summary": """
        SELECT (SELECT COUNT(*) FROM matches) AS total_matches,
               (SELECT COUNT(DISTINCT season) FROM matches) AS seasons,
               (SELECT MIN(season) FROM matches) AS first_season,
               (SELECT MAX(season) FROM matches) AS latest_season,
               (SELECT COUNT(*) FROM deliveries WHERE innings<=2) AS balls_bowled,
               (SELECT SUM(total_runs) FROM deliveries WHERE innings<=2) AS total_runs,
               (SELECT SUM(is_six) FROM deliveries WHERE innings<=2) AS total_sixes,
               (SELECT SUM(is_wicket) FROM deliveries WHERE innings<=2) AS total_wickets""",
    "titles_by_team": """
        SELECT winner AS team, COUNT(*) AS titles FROM matches
        WHERE stage='Final' GROUP BY winner ORDER BY titles DESC, team""",
    "team_performance": """
        SELECT * FROM team_performance WHERE matches_played>=50
        ORDER BY win_pct DESC""",
    "season_summary": "SELECT * FROM season_summary ORDER BY season",
    "toss_analysis": """
        SELECT toss_decision, COUNT(*) AS matches,
               ROUND(100.0*SUM(CASE WHEN toss_winner=winner THEN 1 ELSE 0 END)/COUNT(*),1)
                   AS toss_winner_win_pct
        FROM matches WHERE winner IS NOT NULL GROUP BY toss_decision""",
    "bat_first_vs_chase": """
        SELECT season, COUNT(*) AS matches,
               ROUND(100.0*SUM(CASE WHEN batting_first=winner THEN 1 ELSE 0 END)/COUNT(*),1)
                   AS bat_first_win_pct
        FROM matches WHERE winner IS NOT NULL
        GROUP BY season ORDER BY season""",
    "top_run_scorers": """
        WITH batting AS (
            SELECT batter, SUM(batter_runs) AS runs, SUM(ball_faced) AS balls,
                   SUM(is_six) AS sixes, SUM(is_boundary) AS fours
            FROM deliveries WHERE innings<=2 GROUP BY batter),
        dismissals AS (
            SELECT player_dismissed AS batter, COUNT(*) AS outs
            FROM deliveries WHERE innings<=2 AND player_dismissed IS NOT NULL
              AND dismissal_kind!='retired hurt'
            GROUP BY player_dismissed)
        SELECT b.batter, b.runs, b.balls,
               ROUND(100.0*b.runs/b.balls,1) AS strike_rate,
               ROUND(1.0*b.runs/d.outs,1) AS average, b.fours, b.sixes
        FROM batting b JOIN dismissals d ON d.batter=b.batter
        ORDER BY b.runs DESC LIMIT 10""",
    "top_wicket_takers": """
        SELECT bowler, SUM(bowler_wicket) AS wickets,
               ROUND(SUM(legal_ball)/6.0,1) AS overs,
               ROUND(6.0*SUM(bowler_runs)/SUM(legal_ball),2) AS economy,
               ROUND(1.0*SUM(legal_ball)/SUM(bowler_wicket),1) AS balls_per_wicket
        FROM deliveries WHERE innings<=2
        GROUP BY bowler ORDER BY wickets DESC LIMIT 10""",
    "best_strike_rates": """
        SELECT batter, SUM(batter_runs) AS runs, SUM(ball_faced) AS balls,
               ROUND(100.0*SUM(batter_runs)/SUM(ball_faced),1) AS strike_rate,
               SUM(is_six) AS sixes
        FROM deliveries WHERE innings<=2
        GROUP BY batter HAVING SUM(ball_faced)>=500
        ORDER BY strike_rate DESC LIMIT 10""",
    "best_economy": """
        SELECT bowler, SUM(bowler_wicket) AS wickets,
               ROUND(SUM(legal_ball)/6.0,1) AS overs,
               ROUND(6.0*SUM(bowler_runs)/SUM(legal_ball),2) AS economy
        FROM deliveries WHERE innings<=2
        GROUP BY bowler HAVING SUM(legal_ball)>=1200
        ORDER BY economy ASC LIMIT 10""",
    "phase_analysis": """
        SELECT phase, SUM(legal_ball) AS balls, SUM(total_runs) AS runs,
               ROUND(6.0*SUM(total_runs)/SUM(legal_ball),2) AS run_rate,
               SUM(is_wicket) AS wickets,
               ROUND(100.0*SUM(is_dot)/COUNT(*),1) AS dot_ball_pct,
               SUM(is_six) AS sixes
        FROM deliveries WHERE innings<=2
        GROUP BY phase
        ORDER BY CASE phase WHEN 'Powerplay' THEN 1 WHEN 'Middle' THEN 2 ELSE 3 END""",
    "caps_by_season": """
        WITH season_runs AS (
            SELECT season, batter, SUM(batter_runs) AS runs,
                   RANK() OVER (PARTITION BY season ORDER BY SUM(batter_runs) DESC) AS rnk
            FROM deliveries WHERE innings<=2 GROUP BY season, batter),
        season_wickets AS (
            SELECT season, bowler, SUM(bowler_wicket) AS wickets,
                   RANK() OVER (PARTITION BY season ORDER BY SUM(bowler_wicket) DESC) AS rnk
            FROM deliveries WHERE innings<=2 GROUP BY season, bowler)
        SELECT r.season, r.batter AS orange_cap, r.runs,
               w.bowler AS purple_cap, w.wickets
        FROM season_runs r
        JOIN season_wickets w ON w.season=r.season AND w.rnk=1
        WHERE r.rnk=1 ORDER BY r.season""",
    "venue_analysis": """
        SELECT venue, city, COUNT(*) AS matches,
               ROUND(AVG(innings1_runs),1) AS avg_first_innings
        FROM matches WHERE innings1_runs IS NOT NULL
        GROUP BY venue, city HAVING COUNT(*)>=20
        ORDER BY avg_first_innings DESC LIMIT 10""",
    "player_of_match": """
        SELECT player_of_match, COUNT(*) AS awards FROM matches
        WHERE player_of_match IS NOT NULL
        GROUP BY player_of_match ORDER BY awards DESC LIMIT 10""",
}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    results = {}
    for name, sql in QUERIES.items():
        results[name] = pd.read_sql(sql, conn)
        results[name].to_csv(OUT / f"{name}.csv", index=False)
        print(f"Exported outputs/{name}.csv")
    conn.close()

    kpi = results["kpi_summary"].iloc[0]
    titles = results["titles_by_team"]
    season = results["season_summary"]
    first, latest = season.iloc[0], season.iloc[-1]
    recent = season.tail(3)
    toss = results["toss_analysis"].set_index("toss_decision")
    chase = results["bat_first_vs_chase"]
    overall_bat_first = round(
        (chase["bat_first_win_pct"] * chase["matches"]).sum()
        / chase["matches"].sum(), 1)
    bat = results["top_run_scorers"].iloc[0]
    bowl = results["top_wicket_takers"].iloc[0]
    phase = results["phase_analysis"].set_index("phase")
    venue = results["venue_analysis"].iloc[0]
    team = results["team_performance"].iloc[0]
    title_leaders = " and ".join(
        f"{r.team} ({int(r.titles)})" for r in titles.head(2).itertuples())

    insights = f"""# Key Insights — IPL Cricket Data Analysis

**Dataset:** {int(kpi['total_matches']):,} matches · {int(kpi['seasons'])} seasons
({int(kpi['first_season'])}–{int(kpi['latest_season'])}) ·
{int(kpi['balls_bowled']):,} balls · {int(kpi['total_runs']):,} runs ·
{int(kpi['total_sixes']):,} sixes · {int(kpi['total_wickets']):,} wickets
(ball-by-ball data from Cricsheet, ODC-By 1.0)

## 1. Two franchises own the trophy cabinet
{title_leaders} lead the titles table. The most successful team by win
percentage (min. 50 matches) is {team['team']} at {team['win_pct']:.1f}%
({int(team['wins'])} wins from {int(team['matches_played'])} matches).

## 2. Scoring has exploded — especially since the Impact Player era
League run rate rose from {first['run_rate']:.2f} in {int(first['season'])} to
{latest['run_rate']:.2f} in {int(latest['season'])}, and average first-innings
score from {first['avg_first_innings']:.0f} to {latest['avg_first_innings']:.0f}.
Sixes per match jumped from {first['sixes_per_match']:.1f} to
{latest['sixes_per_match']:.1f}. The last three seasons average
{recent['run_rate'].mean():.2f} runs per over — batting depth (Impact Player),
smaller boundaries and flatter pitches have turned 180 into a par score.

## 3. Chasing is king, and captains know it
Teams batting first win only {overall_bat_first:.1f}% of matches overall.
Captains who win the toss and field win {toss.loc['field','toss_winner_win_pct']:.1f}%
of the time, versus {toss.loc['bat','toss_winner_win_pct']:.1f}% when they choose
to bat — dew and scoreboard clarity make chasing the default strategy.

## 4. The death overs decide matches
Run rate by phase: Powerplay {phase.loc['Powerplay','run_rate']:.2f},
Middle {phase.loc['Middle','run_rate']:.2f}, Death {phase.loc['Death','run_rate']:.2f}
runs per over. But death overs also bring wickets
({int(phase.loc['Death','wickets']):,} of them) — the highest-risk,
highest-reward phase, which is why death bowling is the most valuable
(and expensive) skill at auction.

## 5. Two all-time greats top the charts
{bat['batter']} is the highest run scorer in IPL history with
{int(bat['runs']):,} runs (average {bat['average']:.1f}, strike rate
{bat['strike_rate']:.1f}). {bowl['bowler']} leads the wickets table with
{int(bowl['wickets'])} wickets at an economy of {bowl['economy']:.2f}.

## Venue note
The highest-scoring regular venue is {venue['venue']} ({venue['city']}),
averaging {venue['avg_first_innings']:.1f} in the first innings across
{int(venue['matches'])} matches — bowlers, plan accordingly.
"""
    (OUT / "insights.md").write_text(insights)
    print("Exported outputs/insights.md")
    print("\n" + insights)


if __name__ == "__main__":
    main()
