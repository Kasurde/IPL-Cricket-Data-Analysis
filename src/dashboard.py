"""
Step 5: Interactive dashboard with Streamlit + Plotly.

Run it with:
    streamlit run src/dashboard.py

Filters in the sidebar (season range, team) re-compute every KPI and
chart. Ball-by-ball stats exclude Super Overs (innings > 2).
"""

import pandas as pd
import plotly.express as px
import streamlit as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

st.set_page_config(page_title="IPL Cricket Data Analysis", layout="wide")


@st.cache_data
def load_data():
    matches = pd.read_csv(ROOT / "data" / "matches.csv", parse_dates=["date"])
    deliveries = pd.read_csv(ROOT / "data" / "deliveries.csv")
    deliveries = deliveries[deliveries["innings"] <= 2]
    return matches, deliveries


matches, deliveries = load_data()

# ---------------- Sidebar filters ----------------
st.sidebar.title("Filters")
seasons = sorted(matches["season"].unique())
season_range = st.sidebar.select_slider(
    "Seasons", options=seasons, value=(seasons[0], seasons[-1]))
teams = sorted(set(matches["team1"]) | set(matches["team2"]))
team = st.sidebar.selectbox("Team (or All)", ["All"] + teams)

m = matches[matches["season"].between(*season_range)]
d = deliveries[deliveries["season"].between(*season_range)]
if team != "All":
    m = m[(m["team1"] == team) | (m["team2"] == team)]
    d = d[d["match_id"].isin(m["match_id"])]

# ---------------- Header + KPIs ----------------
st.title("🏏 IPL Cricket Data Analysis")
st.caption(f"{season_range[0]}–{season_range[1]} · {team} · "
           f"Ball-by-ball data from Cricsheet")

decided = m[m["winner"].notna()]
win_pct = (100 * (decided["winner"] == team).mean()
           if team != "All" and len(decided) else None)
run_rate = 6 * d["total_runs"].sum() / d["legal_ball"].sum() if len(d) else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Matches", f"{len(m):,}")
c2.metric("Balls Bowled", f"{len(d):,}")
c3.metric("Total Runs", f"{d['total_runs'].sum():,}")
c4.metric("Sixes", f"{d['is_six'].sum():,}")
c5.metric("Win %" if win_pct is not None else "Run Rate",
          f"{win_pct:.1f}%" if win_pct is not None else f"{run_rate:.2f}")

# ---------------- Row 1: scoring trend + titles ----------------
left, right = st.columns([2, 1])
season_stats = (d.groupby("season")
                .apply(lambda g: 6 * g["total_runs"].sum() / g["legal_ball"].sum())
                .rename("run_rate").reset_index())
fig = px.line(season_stats, x="season", y="run_rate", markers=True,
              title="League Run Rate by Season",
              labels={"season": "Season", "run_rate": "Runs per over"})
left.plotly_chart(fig, use_container_width=True)

finals = matches[matches["stage"] == "Final"]
titles = finals["winner"].value_counts().rename_axis("team").reset_index(name="titles")
fig = px.bar(titles, x="titles", y="team", orientation="h",
             title="IPL Titles by Team", labels={"titles": "Titles", "team": ""})
fig.update_layout(yaxis={"categoryorder": "total ascending"})
right.plotly_chart(fig, use_container_width=True)

# ---------------- Row 2: top batters + bowlers ----------------
left, right = st.columns(2)
batting = (d.groupby("batter")
           .agg(runs=("batter_runs", "sum"), balls=("ball_faced", "sum"))
           .query("balls >= 200").reset_index())
batting["strike_rate"] = 100 * batting["runs"] / batting["balls"]
top_bat = batting.nlargest(10, "runs")
fig = px.bar(top_bat, x="runs", y="batter", orientation="h",
             title="Top Run Scorers", labels={"runs": "Runs", "batter": ""},
             hover_data=["strike_rate"])
fig.update_layout(yaxis={"categoryorder": "total ascending"})
left.plotly_chart(fig, use_container_width=True)

bowling = (d.groupby("bowler")
           .agg(wickets=("bowler_wicket", "sum"),
                balls=("legal_ball", "sum"), runs=("bowler_runs", "sum"))
           .reset_index())
bowling["economy"] = 6 * bowling["runs"] / bowling["balls"]
top_bowl = bowling.nlargest(10, "wickets")
fig = px.bar(top_bowl, x="wickets", y="bowler", orientation="h",
             title="Top Wicket Takers", labels={"wickets": "Wickets", "bowler": ""},
             hover_data=["economy"])
fig.update_layout(yaxis={"categoryorder": "total ascending"})
right.plotly_chart(fig, use_container_width=True)

# ---------------- Row 3: phase + chase ----------------
left, right = st.columns(2)
phase = (d.groupby("phase")
         .apply(lambda g: 6 * g["total_runs"].sum() / g["legal_ball"].sum())
         .reindex(["Powerplay", "Middle", "Death"])
         .rename("run_rate").reset_index())
fig = px.bar(phase, x="phase", y="run_rate",
             title="Run Rate by Match Phase",
             labels={"phase": "", "run_rate": "Runs per over"})
left.plotly_chart(fig, use_container_width=True)

chase = (decided.groupby("season")
         .apply(lambda g: 100 * (g["batting_first"] == g["winner"]).mean())
         .rename("bat_first_win_pct").reset_index())
fig = px.line(chase, x="season", y="bat_first_win_pct", markers=True,
              title="Bat-First Win % by Season (below 50 = chasing wins)",
              labels={"season": "Season", "bat_first_win_pct": "Bat-first win %"})
fig.add_hline(y=50, line_dash="dash")
right.plotly_chart(fig, use_container_width=True)

st.caption("Data: Cricsheet (ODC-By 1.0). Built with Python "
           "(pandas, Plotly, Streamlit) + SQL (SQLite).")
