"""
Build a one-page dashboard preview image for the README.

GitHub READMEs cannot run Streamlit/Plotly, so this renders the headline
view as a static image (SVG for the README, PNG for sharing) with
matplotlib: KPI cards, scoring trend, titles, top players, match phases.

Run:  python src/build_dashboard_image.py
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

NAVY, TEAL, CORAL, AMBER, PURPLE, GREY = (
    "#1b2a4a", "#0e9594", "#f45b69", "#f2a541", "#6c5ce7", "#6b7280")
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#d1d5db",
    "axes.labelcolor": GREY,
    "xtick.color": GREY,
    "ytick.color": GREY,
    "svg.fonttype": "none",
})


def style_ax(ax, title):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold",
                 color=NAVY, pad=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e5e7eb", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9)


def main() -> None:
    matches = pd.read_csv(ROOT / "data" / "matches.csv")
    d = pd.read_csv(ROOT / "data" / "deliveries.csv")
    d = d[d["innings"] <= 2]

    fig = plt.figure(figsize=(16, 9), facecolor="#f6f7fb")
    gs = fig.add_gridspec(2, 6, hspace=0.6, wspace=0.55,
                          left=0.07, right=0.975, top=0.68, bottom=0.07)
    fig.text(0.045, 0.945, "IPL Cricket Data Analysis", fontsize=24,
             fontweight="bold", color=NAVY)
    fig.text(0.045, 0.915,
             f"{len(matches):,} matches  ·  {matches['season'].min()}–"
             f"{matches['season'].max()}  ·  {len(d):,} balls  ·  "
             f"Power BI + Python + SQL  ·  Data: Cricsheet",
             fontsize=12, color=GREY)

    kpis = [
        ("MATCHES", f"{len(matches):,}"),
        ("SEASONS", f"{matches['season'].nunique()}"),
        ("BALLS BOWLED", f"{len(d):,}"),
        ("TOTAL RUNS", f"{d['total_runs'].sum():,}"),
        ("SIXES", f"{d['is_six'].sum():,}"),
        ("WICKETS", f"{d['is_wicket'].sum():,}"),
    ]
    for i, (label, value) in enumerate(kpis):
        ax = fig.add_axes([0.045 + i * 0.156, 0.745, 0.142, 0.115])
        ax.axis("off")
        ax.add_patch(FancyBboxPatch(
            (0, 0), 1, 1, boxstyle="round,pad=0.02,rounding_size=0.06",
            facecolor="white", edgecolor="#e5e7eb", transform=ax.transAxes))
        ax.text(0.08, 0.68, label, fontsize=9, color=GREY,
                fontweight="bold", transform=ax.transAxes)
        ax.text(0.08, 0.28, value, fontsize=17, color=NAVY,
                fontweight="bold", transform=ax.transAxes)

    # ---- Scoring trend ----
    ax = fig.add_subplot(gs[0, 0:4])
    season = d.groupby("season").apply(
        lambda g: 6 * g["total_runs"].sum() / g["legal_ball"].sum())
    ax.plot(season.index, season.values, color=NAVY, lw=2.4,
            marker="o", ms=4, label="Run rate")
    ax.fill_between(season.index, season.values, color=NAVY, alpha=0.07)
    for x, y in [(season.index[0], season.iloc[0]),
                 (season.index[-1], season.iloc[-1])]:
        ax.annotate(f"{y:.2f}", (x, y), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=10,
                    fontweight="bold", color=NAVY)
    ax.set_ylabel("Runs per over")
    ax.set_xticks(range(int(season.index.min()), int(season.index.max()) + 1, 3))
    ax.set_ylim(season.min() - 0.4, season.max() + 0.5)
    style_ax(ax, "League Run Rate by Season — scoring keeps climbing")
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.7)

    # ---- Titles ----
    ax = fig.add_subplot(gs[0, 4:6])
    titles = (matches[matches["stage"] == "Final"]["winner"]
              .value_counts().sort_values())
    short = {"Chennai Super Kings": "CSK", "Mumbai Indians": "MI",
             "Kolkata Knight Riders": "KKR",
             "Royal Challengers Bengaluru": "RCB",
             "Rajasthan Royals": "RR", "Deccan Chargers": "Deccan Chargers",
             "Sunrisers Hyderabad": "SRH", "Gujarat Titans": "GT"}
    bars = ax.barh([short.get(t, t) for t in titles.index], titles.values,
                   height=0.55, color=AMBER)
    for bar, value in zip(bars, titles.values):
        ax.text(value + 0.08, bar.get_y() + bar.get_height() / 2,
                str(value), va="center", fontsize=10,
                fontweight="bold", color=NAVY)
    ax.set_xlim(0, titles.max() * 1.18)
    ax.set_xlabel("Titles")
    ax.tick_params(labelsize=8.5)
    style_ax(ax, "IPL Titles by Team")

    # ---- Top run scorers ----
    ax = fig.add_subplot(gs[1, 0:2])
    top_bat = d.groupby("batter")["batter_runs"].sum().nlargest(5).sort_values()
    bars = ax.barh(top_bat.index, top_bat.values, height=0.55, color=TEAL)
    for bar, value in zip(bars, top_bat.values):
        ax.text(value + 120, bar.get_y() + bar.get_height() / 2,
                f"{value:,}", va="center", fontsize=9, color=NAVY)
    ax.set_xlim(0, top_bat.max() * 1.22)
    ax.set_xlabel("Runs")
    style_ax(ax, "Top 5 Run Scorers")

    # ---- Top wicket takers ----
    ax = fig.add_subplot(gs[1, 2:4])
    top_bowl = d.groupby("bowler")["bowler_wicket"].sum().nlargest(5).sort_values()
    bars = ax.barh(top_bowl.index, top_bowl.values, height=0.55, color=CORAL)
    for bar, value in zip(bars, top_bowl.values):
        ax.text(value + 3, bar.get_y() + bar.get_height() / 2,
                str(value), va="center", fontsize=9, color=NAVY)
    ax.set_xlim(0, top_bowl.max() * 1.2)
    ax.set_xlabel("Wickets")
    style_ax(ax, "Top 5 Wicket Takers")

    # ---- Phase run rates ----
    ax = fig.add_subplot(gs[1, 4:6])
    phase = (d.groupby("phase").apply(
        lambda g: 6 * g["total_runs"].sum() / g["legal_ball"].sum())
        .reindex(["Powerplay", "Middle", "Death"]))
    bars = ax.bar(phase.index, phase.values, width=0.55,
                  color=[PURPLE, NAVY, CORAL])
    for bar, value in zip(bars, phase.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.15,
                f"{value:.2f}", ha="center", fontsize=10,
                fontweight="bold", color=NAVY)
    ax.set_ylim(0, phase.max() * 1.18)
    ax.set_ylabel("Runs per over")
    style_ax(ax, "Run Rate by Match Phase")
    ax.grid(axis="y", color="#e5e7eb", linewidth=0.7)

    ASSETS.mkdir(exist_ok=True)
    fig.savefig(ASSETS / "dashboard.svg", facecolor=fig.get_facecolor())
    fig.savefig(ASSETS / "dashboard.png", dpi=150,
                facecolor=fig.get_facecolor())
    print(f"Dashboard preview written: {ASSETS / 'dashboard.svg'}")
    print(f"Dashboard preview written: {ASSETS / 'dashboard.png'}")


if __name__ == "__main__":
    main()
