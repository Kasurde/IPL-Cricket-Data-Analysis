# 🏏 IPL Cricket Data Analysis — Power BI + Python + SQL

An end-to-end data analyst portfolio project using **real IPL ball-by-ball
data**: Python downloads and cleans 1,200+ JSON match files → SQL answers
15 business/sporting questions → **Power BI** presents the interactive
dashboard → written insights.

> **Data source:** [Cricsheet](https://cricsheet.org/downloads/)
> (`ipl_json.zip`), licensed under the Open Data Commons Attribution
> License (ODC-By 1.0). Every match from 2008 to the latest completed
> season. Credit Cricsheet when you share this project.

## 📊 Dashboard preview

![IPL Cricket Data Analysis Dashboard](assets/dashboard.svg)

*One-page view: KPI cards, league run-rate trend, titles by team, top
run scorers and wicket takers, and run rate by match phase. The full
interactive report is built in **Power BI** — see
[`powerbi/README_POWERBI.md`](powerbi/README_POWERBI.md) for the data
model, DAX measures, and page-by-page build guide. A Streamlit/HTML
version is also included (`streamlit run src/dashboard.py`).*

## Questions this project answers

1. Which franchises are the most successful — by titles and by win %?
2. How has scoring changed across 19 seasons, especially recently?
3. Does winning the toss matter? Is chasing really king?
4. Who are the greatest batters and bowlers in IPL history — by volume,
   average, strike rate, and economy?
5. Which match phase decides games, and which venues are batting paradises?

## Tools

- **Power BI** — star-schema data model, 30+ DAX measures, 5-page interactive report (see [`powerbi/`](powerbi/))
- **Python** — pandas (parsing/cleaning), Plotly + matplotlib (charts), Streamlit (dashboard)
- **SQL** — SQLite: schema, views, CTEs, window functions (`RANK() OVER (PARTITION BY season ...)`)
- **Output** — Power BI report + dashboard preview + CSV result tables + insights report

## Headline numbers

| KPI | Value |
|---|---|
| Matches analysed | 1,243 (2008–2026, 19 seasons) |
| Balls bowled | 295,557 |
| Total runs | 401,423 |
| Sixes | 15,763 |
| Wickets | 14,674 |
| Most titles | Chennai Super Kings & Mumbai Indians (5 each) |
| Most runs | V Kohli — 9,336 |
| Most wickets | YS Chahal — 233 |

## Key insights

1. **Two franchises own the trophy cabinet.** CSK and MI have 5 titles
   each; KKR has 3 and RCB 2. By win percentage, Gujarat Titans lead
   (61.0%), ahead of CSK (55.8%) and MI (54.0%).
2. **Scoring has exploded.** League run rate rose from 8.31 (2008) to
   9.88 (2026); average first-innings score from 161 to 193; sixes per
   match from 10.7 to 19.3. The Impact Player era has turned 180 into
   a par score.
3. **Chasing is king.** Teams batting first win only 45.5% of matches.
   Captains who win the toss and field win 54.4%, vs 45.4% when they
   choose to bat.
4. **Death overs decide matches.** Run rate by phase: Powerplay 8.09,
   Middle 7.95, Death 10.06 — but death overs also produce the most
   wickets per ball, making death bowling the most valuable auction skill.
5. **All-time greats.** Kohli (9,336 runs, avg 40.4) and Chahal
   (233 wickets) top the career charts; AB de Villiers has the most
   Player of the Match awards (25).

Full findings: [`outputs/insights.md`](outputs/insights.md)

## 📋 Output

Sample results from the SQL analysis (full tables in [`outputs/`](outputs/)):

**Titles and win percentage:**

| Team | Titles | Matches | Wins | Win % |
|---|---:|---:|---:|---:|
| Chennai Super Kings | 5 | 265 | 148 | 55.8% |
| Mumbai Indians | 5 | 291 | 157 | 54.0% |
| Kolkata Knight Riders | 3 | 276 | 142 | 51.4% |
| Royal Challengers Bengaluru | 2 | 283 | 145 | 51.2% |
| Gujarat Titans | 1 | 77 | 47 | 61.0% |
| Rajasthan Royals | 1 | 249 | 125 | 50.2% |
| Sunrisers Hyderabad | 1 | 210 | 103 | 49.0% |
| Deccan Chargers | 1 | 75 | 29 | 38.7% |

**Top 5 run scorers of all time:**

| Batter | Runs | Balls | Strike rate | Average | 4s | 6s |
|---|---:|---:|---:|---:|---:|---:|
| V Kohli | 9,336 | 6,926 | 134.8 | 40.4 | 845 | 317 |
| RG Sharma | 7,329 | 5,514 | 132.9 | 29.9 | 661 | 324 |
| S Dhawan | 6,769 | 5,324 | 127.1 | 35.3 | 768 | 153 |
| DA Warner | 6,565 | 4,697 | 139.8 | 40.5 | 663 | 236 |
| KL Rahul | 5,815 | 4,179 | 139.1 | 46.2 | 508 | 239 |

**Top 5 wicket takers of all time:**

| Bowler | Wickets | Overs | Economy | Balls/wicket |
|---|---:|---:|---:|---:|
| YS Chahal | 233 | 672.8 | 8.05 | 17.3 |
| B Kumar | 226 | 766.7 | 7.71 | 20.4 |
| SP Narine | 207 | 775.2 | 6.79 | 22.5 |
| PP Chawla | 192 | 641.7 | 7.96 | 20.1 |
| JJ Bumrah | 187 | 605.2 | 7.34 | 19.4 |

**Run rate by match phase:**

| Phase | Balls | Runs | Run rate | Wickets | Dot-ball % | Sixes |
|---|---:|---:|---:|---:|---:|---:|
| Powerplay (1–6) | 89,161 | 120,188 | 8.09 | 3,583 | 44.5% | 3,767 |
| Middle (7–15) | 131,536 | 174,283 | 7.95 | 5,708 | 30.8% | 6,488 |
| Death (16–20) | 63,796 | 106,952 | 10.06 | 5,383 | 27.0% | 5,508 |

**Scoring explosion — first vs latest seasons:**

| Season | Matches | Run rate | Sixes/match | Avg 1st innings |
|---|---:|---:|---:|---:|
| 2008 | 58 | 8.31 | 10.7 | 161.0 |
| 2016 | 60 | 8.31 | 10.7 | 162.6 |
| 2020 | 60 | 8.29 | 12.3 | 169.5 |
| 2024 | 71 | 9.56 | 17.8 | 189.6 |
| 2026 | 74 | 9.88 | 19.3 | 193.0 |

## How to run

```bash
pip install -r requirements.txt

# Full pipeline: download -> parse/clean -> database -> analysis -> dashboards
python run_project.py

# Then either open the standalone dashboard:
#   outputs/dashboard.html
# or launch the interactive Streamlit version:
streamlit run src/dashboard.py
```

**Power BI version:** open Power BI Desktop and follow
[`powerbi/README_POWERBI.md`](powerbi/README_POWERBI.md) — load
`data/matches.csv` + `data/deliveries.csv`, create the dimension tables
and relationships, paste the DAX measures from
[`powerbi/measures.dax`](powerbi/measures.dax), and build the 5 report
pages from [`powerbi/dashboard_pages.md`](powerbi/dashboard_pages.md).
Save the report as `powerbi/IPL_Cricket_Dashboard.pbix`.

> Note: `data/deliveries.csv` (~38 MB) and the raw download are generated
> by the pipeline and intentionally not committed to Git — run
> `python run_project.py` once and everything is rebuilt locally.

## Project structure

```
ipl-cricket-data-analysis/
├── run_project.py                  # runs every step in order
├── requirements.txt
├── assets/
│   └── dashboard.svg                   # dashboard preview shown above
├── powerbi/
│   ├── README_POWERBI.md               # Power BI build guide (model + steps)
│   ├── measures.dax                    # 30+ DAX measures
│   ├── power_query.m                   # Power Query (M) load queries
│   └── dashboard_pages.md              # 5-page report visual spec
├── data/
│   ├── matches.csv                     # one row per match (1,243)
│   ├── deliveries.csv                  # one row per ball (295,732; generated)
│   └── ipl.db                          # SQLite database (generated)
├── sql/
│   ├── 01_schema.sql                   # tables, indexes, views
│   └── 02_analysis_queries.sql         # 15 questions in SQL
├── src/
│   ├── download_data.py                # Step 1: fetch Cricsheet data
│   ├── prepare_data.py                 # Step 2: parse JSON + clean
│   ├── build_database.py               # Step 3: load into SQLite
│   ├── analysis.py                     # Step 4: SQL analysis + insights
│   ├── dashboard.py                    # Step 5: Streamlit dashboard
│   ├── build_html_dashboard.py         # Step 5 alt: standalone HTML
│   └── build_dashboard_image.py        # Step 6: README dashboard preview
└── outputs/
    ├── dashboard.html
    ├── insights.md
    └── *.csv                           # one result table per question
```

## Data cleaning decisions (Step 2)

- Parsed 1,243 per-match JSON files into `matches` + `deliveries` tables
- Season labels (`2007/08`, `2020/21`) converted to plain years (2008, 2020)
- Franchise renames mapped to current names (Delhi Daredevils → Delhi
  Capitals, Kings XI Punjab → Punjab Kings, RCB Bangalore → Bengaluru)
  so team history isn't split across identities
- Tied matches: Super Over (eliminator) winner recorded as match winner;
  no-result matches excluded from win percentages
- Super Over deliveries (innings > 2) excluded from player/team stats,
  matching official records
- Each ball tagged with phase (Powerplay/Middle/Death), legal-ball and
  ball-faced flags (wides/no-balls handled correctly), and bowler runs
  (byes/leg-byes not charged to the bowler)

## SQL highlights (Steps 3–4)

- Orange/Purple Cap per season with `RANK() OVER (PARTITION BY season ...)`
- Team win % via `UNION ALL` over both team columns
- Batting average + strike rate by joining runs to dismissals (CTEs)
- Economy and balls-per-wicket with correct legal-ball counting
- Phase analysis and venue scoring with `CASE` + `HAVING` filters

## Resume bullets

- Built an end-to-end IPL analytics project (Power BI, Python, SQL) on
  1,243 matches / 295,557 ball-by-ball deliveries from Cricsheet,
  parsing 1,200+ JSON files into a relational SQLite database and a
  star-schema Power BI model with 30+ DAX measures.
- Wrote 15 SQL queries (CTEs, window functions, joins) covering team,
  player, venue, toss, and match-phase analysis; found league run rate
  rose from 8.31 to 9.88 and chasing teams win 54.5% of matches.
- Built a 5-page Power BI report (executive overview, team, batting,
  bowling, match insights) with synced season slicers, plus a README
  dashboard preview and documented data-cleaning decisions
  (franchise renames, Super Over handling, legal-ball rules).

## Next steps to level it up

- Add a win-probability model (logistic regression on chase state)
- Player matchup analysis (batter vs bowler head-to-head)
- Auction value analysis: performance vs price by role
- Publish the Power BI report to Power BI Service and link it here
