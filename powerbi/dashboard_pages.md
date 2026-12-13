# Power BI Report Pages — Visual-by-Visual Spec

Build these 5 pages in order. Every page gets a season slicer
(`DimSeason[season]`) synced across pages (View → Sync slicers).
Measures referenced are defined in [`measures.dax`](measures.dax).

---

## Page 1 — Executive Overview

The page recruiters see first. Mirror the README dashboard preview.

| Visual | Type | Fields / measures | Notes |
|---|---|---|---|
| KPI cards (×6) | Card | Total Matches, Seasons Played, Balls Bowled, Total Runs, Sixes, Wickets | One row across the top |
| Run rate trend | Line chart | Axis: `DimSeason[season]`, Values: Run Rate | Data labels on first/last point; title "League Run Rate by Season" |
| Titles | Bar chart | Axis: `matches[winner]`, Values: Titles | Filter: `matches[stage]` = Final (visual-level filter); sort descending; data labels on |
| Top run scorers | Bar chart | Axis: `deliveries[batter]`, Values: Batter Runs | Top N filter: Top 5 by Batter Runs |
| Top wicket takers | Bar chart | Axis: `deliveries[bowler]`, Values: Bowler Wickets | Top N filter: Top 5 |
| Phase run rate | Column chart | Axis: `DimPhase[phase]`, Values: Run Rate | Data labels on; phases sorted by phase_order |

## Page 2 — Team Analysis

| Visual | Type | Fields / measures | Notes |
|---|---|---|---|
| Win % by team | Bar chart | Axis: `DimTeam[team]`, Values: Team Win % | Visual filter: Team Matches ≥ 50; sort descending |
| Titles vs win % | Scatter | X: Team Win %, Y: Titles (grouped by winner won't align — use a table instead if messy) | Optional; label points with team |
| Team table | Table | DimTeam[team], Team Matches, Team Wins, Team Win % | Conditional formatting: data bars on Win % |
| Bat first vs chase | Line chart | Axis: season, Values: Bat First Win % | Add constant line at 50% (Analytics pane) |
| Venue scoring | Bar chart | Axis: `matches[venue]`, Values: Avg First Innings | Top 10; visual filter: count of matches ≥ 20 (use Total Matches measure) |

## Page 3 — Batting

| Visual | Type | Fields / measures | Notes |
|---|---|---|---|
| Top run scorers | Bar chart | Axis: batter, Values: Batter Runs | Top 10 |
| Average vs strike rate | Scatter | X: Strike Rate, Y: Batting Average, Details: batter, Size: Batter Runs | Visual filter: Balls Faced ≥ 500 |
| Batting table | Table | batter, Batter Runs, Balls Faced, Batting Average, Strike Rate, Sixes, Fours | Sort by Batter Runs desc; Top 15 |
| Orange Cap by season | Table | season, batter, Batter Runs | Use a measure/filter: show only max per season via Top N per season is complex — simpler: import `outputs/caps_by_season.csv` as a small table and display it |
| Most sixes | Bar chart | Axis: batter, Values: Sixes | Top 10 |

## Page 4 — Bowling

| Visual | Type | Fields / measures | Notes |
|---|---|---|---|
| Top wicket takers | Bar chart | Axis: bowler, Values: Bowler Wickets | Top 10 |
| Economy vs wickets | Scatter | X: Economy, Y: Bowler Wickets, Details: bowler | Visual filter: Overs Bowled ≥ 200; lower-left = best |
| Bowling table | Table | bowler, Bowler Wickets, Overs Bowled, Economy, Bowling Strike Rate | Sort by wickets desc; Top 15 |
| Purple Cap by season | Table | From `outputs/caps_by_season.csv` (import as table) | Same approach as Orange Cap |
| Dot ball % by phase | Column chart | Axis: phase, Values: Dot Ball % | Shows Powerplay pressure |

## Page 5 — Match Insights

| Visual | Type | Fields / measures | Notes |
|---|---|---|---|
| Toss decision split | Donut chart | Legend: `matches[toss_decision]`, Values: Total Matches | Shows captains prefer fielding |
| Toss outcome KPIs | Cards | Toss Winner Win %, Field First Win %, Bat First Decision Win %, Chase Win % | The "chasing is king" story |
| Phase × season heatmap | Matrix | Rows: season, Columns: phase, Values: Run Rate | Conditional formatting: colour scale |
| Sixes per match trend | Line chart | Axis: season, Values: Sixes Per Match | The scoring explosion |
| Player of the Match | Bar chart | Axis: `matches[player_of_match]`, Values: Player Of Match Awards | Top 10 |

---

## Formatting checklist

- [ ] 16:9 pages, consistent title textbox on each page
- [ ] Theme: navy `#1B2A4A`, teal `#0E9594`, coral `#F45B69`, amber `#F2A541`
- [ ] Season slicer synced across all pages
- [ ] Percentages 1 decimal; run rate/economy 2 decimals; thousands separators on
- [ ] Footer: "Data: Cricsheet (ODC-By 1.0) · Python + SQL + Power BI"
- [ ] Alt text on key visuals (Format → General → Alt text) — accessibility points
- [ ] Saved as `powerbi/IPL_Cricket_Dashboard.pbix`
