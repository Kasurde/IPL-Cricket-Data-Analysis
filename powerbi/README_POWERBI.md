# IPL Dashboard in Power BI — Step-by-Step Build Guide

This project uses **Power BI + Python + SQL**:

- **Python** downloads and cleans the Cricsheet data (`src/download_data.py`, `src/prepare_data.py`)
- **SQL** answers the analysis questions (`sql/02_analysis_queries.sql`)
- **Power BI** presents the interactive dashboard (this guide)

Power BI Desktop is Windows-only and `.pbix` files can't be generated
from Linux, so this folder contains everything you need to build the
report in ~30–45 minutes: the data model, every DAX measure
([`measures.dax`](measures.dax)), Power Query code
([`power_query.m`](power_query.m)), and the exact page/visual layout
([`dashboard_pages.md`](dashboard_pages.md)). Building it yourself is
also the point — you'll be able to explain every visual in an interview.
Save your finished file as `powerbi/IPL_Cricket_Dashboard.pbix` and
commit it to this repo.

## Step 0: Prepare the data

```bash
pip install -r requirements.txt
python run_project.py
```

This creates `data/matches.csv` (1,243 rows) and
`data/deliveries.csv` (295,732 rows).

## Step 1: Load the data

1. Open **Power BI Desktop** → **Get data → Text/CSV**
2. Load `data/matches.csv`, then repeat for `data/deliveries.csv`
3. Click **Transform Data** and check types: `season`, runs and wickets
   as whole numbers; `date` as date; everything else text.
   (Or paste the explicit queries from `power_query.m` via
   **New Source → Blank Query → Advanced Editor**.)

## Step 2: Create dimension tables

**Modelling → New table**, paste each of these (also at the bottom of
`measures.dax`):

```DAX
DimSeason =
SELECTCOLUMNS ( DISTINCT ( matches[season] ), "season", matches[season] )
```

```DAX
DimTeam =
DISTINCT (
    UNION (
        SELECTCOLUMNS ( matches, "team", matches[team1] ),
        SELECTCOLUMNS ( matches, "team", matches[team2] )
    )
)
```

```DAX
DimPhase =
DATATABLE (
    "phase", STRING,
    "phase_order", INTEGER,
    { { "Powerplay", 1 }, { "Middle", 2 }, { "Death", 3 } }
)
```

Select `DimPhase[phase]` → **Column tools → Sort by column →
phase_order**, so phases always display Powerplay → Middle → Death.

## Step 3: Relationships (Model view)

Create these relationships (all **single direction**, dimension → fact):

| From | To | Cardinality |
|---|---|---|
| `DimSeason[season]` | `matches[season]` | One-to-many |
| `DimSeason[season]` | `deliveries[season]` | One-to-many |
| `matches[match_id]` | `deliveries[match_id]` | One-to-many |
| `DimPhase[phase]` | `deliveries[phase]` | One-to-many |

`DimTeam` stays **disconnected** on purpose: a team appears as team1,
team2, winner, toss winner and batting/bowling team, so team measures
(`Team Matches`, `Team Wins`, `Team Win %`) use `SELECTEDVALUE` +
`FILTER` instead of a relationship. Being able to explain *why* is a
great interview answer.

Hide the raw ID/flag columns you don't need in report view
(`match_id`, `legal_ball`, `ball_faced`, etc. — right-click → Hide)
to keep the field list clean. Keep them in the model; measures use them.

## Step 4: Add the DAX measures

Open [`measures.dax`](measures.dax) and create each measure in order
(**Modelling → New measure**). Match KPIs go on the `matches` table,
ball-by-ball measures on `deliveries`. Format percentages as % with
1 decimal, run rate/economy with 2 decimals.

## Step 5: Build the 5 report pages

Follow [`dashboard_pages.md`](dashboard_pages.md) page by page:
Executive Overview, Team Analysis, Batting, Bowling, Match Insights.
Each visual lists its type, fields, measures, sorting and filters.

## Step 6: Format like a portfolio piece

- Page size: **16:9** (View → Page view → 16:9)
- Theme colours: navy `#1B2A4A`, teal `#0E9594`, coral `#F45B69`,
  amber `#F2A541`, purple `#6C5CE7` (View → Themes → Customize)
- Font: Segoe UI; KPI card values 28–32pt bold
- Turn on data labels only where they help (titles, phase run rates)
- Add a title textbox and a footer: *"Data: Cricsheet (ODC-By 1.0) ·
  Python + SQL + Power BI"*
- Slicers on every page: `DimSeason[season]` (dropdown or slider)

## Step 7: Publish and showcase

1. **File → Save** as `powerbi/IPL_Cricket_Dashboard.pbix`
2. Screenshot the Executive Overview page and replace
   `assets/dashboard.svg` reference in the main README if you prefer
   your Power BI screenshot as the preview
3. Optional: **Publish** to Power BI Service (free account) and add the
   public link to the README — recruiters love a live dashboard
4. Commit the `.pbix` to GitHub so the repo contains the full stack:
   Python pipeline + SQL queries + Power BI report

## Interview talking points

- Why Super Overs are excluded from player stats (`innings <= 2`)
- Why `DimTeam` is disconnected and how `SELECTEDVALUE` measures work
- Legal balls vs balls faced (wides/no-balls) in run rate, strike rate
  and economy calculations
- Star-schema thinking: dimensions (season, phase, team) + facts
  (matches, deliveries)
- How the same questions were answered in SQL first, then rebuilt as
  DAX measures — and cross-checked against each other
