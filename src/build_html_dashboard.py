"""
Step 5 (alternative): Build a standalone HTML dashboard.

A single file you can open in any browser or attach to a portfolio,
without running Streamlit. Charts are Plotly, so they stay interactive.
"""

import pandas as pd
import plotly.express as px
import plotly.io as pio
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "outputs" / "dashboard.html"
TEMPLATE = "plotly_white"


def main() -> None:
    matches = pd.read_csv(ROOT / "data" / "matches.csv")
    d = pd.read_csv(ROOT / "data" / "deliveries.csv")
    d = d[d["innings"] <= 2]

    kpis = [
        ("Matches", f"{len(matches):,}"),
        ("Seasons", f"{matches['season'].nunique()} "
                    f"({matches['season'].min()}–{matches['season'].max()})"),
        ("Balls Bowled", f"{len(d):,}"),
        ("Total Runs", f"{d['total_runs'].sum():,}"),
        ("Sixes", f"{d['is_six'].sum():,}"),
        ("Wickets", f"{d['is_wicket'].sum():,}"),
    ]
    cards = "".join(
        f'<div class="card"><div class="label">{label}</div>'
        f'<div class="value">{value}</div></div>'
        for label, value in kpis)

    season_stats = (d.groupby("season")
                    .apply(lambda g: 6 * g["total_runs"].sum() / g["legal_ball"].sum())
                    .rename("run_rate").reset_index())
    fig_trend = px.line(season_stats, x="season", y="run_rate", markers=True,
                        title="League Run Rate by Season — scoring keeps climbing",
                        labels={"season": "Season", "run_rate": "Runs per over"},
                        template=TEMPLATE)

    titles = (matches[matches["stage"] == "Final"]["winner"].value_counts()
              .rename_axis("team").reset_index(name="titles"))
    fig_titles = px.bar(titles, x="titles", y="team", orientation="h",
                        title="IPL Titles by Team",
                        labels={"titles": "Titles", "team": ""}, template=TEMPLATE)
    fig_titles.update_layout(yaxis={"categoryorder": "total ascending"})

    batting = (d.groupby("batter")["batter_runs"].sum()
               .nlargest(10).rename_axis("batter").reset_index(name="runs"))
    fig_bat = px.bar(batting, x="runs", y="batter", orientation="h",
                     title="Top 10 Run Scorers of All Time",
                     labels={"runs": "Runs", "batter": ""}, template=TEMPLATE)
    fig_bat.update_layout(yaxis={"categoryorder": "total ascending"})

    bowling = (d.groupby("bowler")["bowler_wicket"].sum()
               .nlargest(10).rename_axis("bowler").reset_index(name="wickets"))
    fig_bowl = px.bar(bowling, x="wickets", y="bowler", orientation="h",
                      title="Top 10 Wicket Takers of All Time",
                      labels={"wickets": "Wickets", "bowler": ""}, template=TEMPLATE)
    fig_bowl.update_layout(yaxis={"categoryorder": "total ascending"})

    phase = (d.groupby("phase")
             .apply(lambda g: 6 * g["total_runs"].sum() / g["legal_ball"].sum())
             .reindex(["Powerplay", "Middle", "Death"])
             .rename("run_rate").reset_index())
    fig_phase = px.bar(phase, x="phase", y="run_rate",
                       title="Run Rate by Match Phase",
                       labels={"phase": "", "run_rate": "Runs per over"},
                       template=TEMPLATE)

    decided = matches[matches["winner"].notna()]
    chase = (decided.groupby("season")
             .apply(lambda g: 100 * (g["batting_first"] == g["winner"]).mean())
             .rename("bat_first_win_pct").reset_index())
    fig_chase = px.line(chase, x="season", y="bat_first_win_pct", markers=True,
                        title="Bat-First Win % by Season (below 50 = chasing wins)",
                        labels={"season": "Season",
                                "bat_first_win_pct": "Bat-first win %"},
                        template=TEMPLATE)
    fig_chase.add_hline(y=50, line_dash="dash")

    figs = [fig_trend, fig_titles, fig_bat, fig_bowl, fig_phase, fig_chase]
    chart_html = "".join(
        pio.to_html(fig, full_html=False, include_plotlyjs=(i == 0))
        for i, fig in enumerate(figs))

    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IPL Cricket Data Analysis</title>
<style>
  body {{ font-family: -apple-system, Segoe UI, Roboto, sans-serif;
          margin: 0; background: #f6f7fb; color: #1a1d26; }}
  header {{ background: #1b2a4a; color: #fff; padding: 28px 32px; }}
  header h1 {{ margin: 0 0 6px; font-size: 28px; }}
  header p {{ margin: 0; opacity: .85; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
            gap: 14px; padding: 22px 32px 6px; }}
  .card {{ background: #fff; border-radius: 12px; padding: 16px 18px;
           box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  .label {{ font-size: 12px; text-transform: uppercase; letter-spacing: .06em;
            color: #6b7280; }}
  .value {{ font-size: 24px; font-weight: 700; margin-top: 4px; }}
  .charts {{ padding: 10px 22px 30px; }}
  .charts > div {{ background: #fff; border-radius: 12px; margin: 14px 0;
                   box-shadow: 0 1px 4px rgba(0,0,0,.08); }}
  footer {{ padding: 0 32px 28px; color: #6b7280; font-size: 13px; }}
</style></head><body>
<header>
  <h1>🏏 IPL Cricket Data Analysis</h1>
  <p>{len(matches):,} matches · {matches['season'].min()}–{matches['season'].max()}
     · Power BI + Python + SQL · Ball-by-ball data from Cricsheet</p>
</header>
<section class="cards">{cards}</section>
<section class="charts">{chart_html}</section>
<footer>Key findings are in outputs/insights.md. Data: Cricsheet, ODC-By 1.0.
Rebuild this file any time with: python src/build_html_dashboard.py</footer>
</body></html>"""

    OUT_PATH.parent.mkdir(exist_ok=True)
    OUT_PATH.write_text(html)
    print(f"Dashboard written: {OUT_PATH}")


if __name__ == "__main__":
    main()
