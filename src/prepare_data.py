"""
Step 2: Parse the Cricsheet JSON files into two clean tables.

Outputs:
  data/matches.csv     one row per match (teams, toss, winner, venue...)
  data/deliveries.csv  one row per ball bowled (batter, bowler, runs...)

Cleaning / standardisation decisions (document these in interviews):
  - Season labels like "2007/08" and "2020/21" become plain years
    (2008, 2020) so seasons sort and filter correctly.
  - Franchise renames are mapped to current names so a team's history is
    not split across identities:
        Delhi Daredevils          -> Delhi Capitals
        Kings XI Punjab           -> Punjab Kings
        Royal Challengers Bangalore -> Royal Challengers Bengaluru
        Rising Pune Supergiants   -> Rising Pune Supergiant
    (Defunct teams like Deccan Chargers keep their own name.)
  - Tied matches decided by a Super Over: the eliminator winner is
    recorded as the match winner, with result = "tie (super over)".
  - No-result matches keep winner = empty and are excluded from win %.
  - Each delivery gets a match phase: Powerplay (overs 1-6),
    Middle (7-15), Death (16-20).
  - legal_ball = 0 for wides and no-balls (they don't count towards the
    over); balls_faced excludes wides only.
"""

import json
import zipfile
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "data" / "raw" / "ipl_json.zip"
MATCHES_PATH = ROOT / "data" / "matches.csv"
DELIVERIES_PATH = ROOT / "data" / "deliveries.csv"

TEAM_RENAMES = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}

BOWLER_WICKET_KINDS = {
    "bowled", "caught", "caught and bowled", "lbw", "stumped", "hit wicket",
}


def clean_team(name: str) -> str:
    return TEAM_RENAMES.get(name, name)


def season_year(season) -> int:
    """'2007/08' -> 2008, '2020/21' -> 2020, 2017 -> 2017."""
    s = str(season)
    if "/" in s:
        first, second = s.split("/")
        # 2007/08 was played in 2008; 2020/21 was played in 2020
        return int(first) + 1 if second == "08" or second == "10" else int(first)
    return int(s)


def phase(over_number: int) -> str:
    if over_number <= 6:
        return "Powerplay"
    if over_number <= 15:
        return "Middle"
    return "Death"


def parse_match(match_id: str, data: dict):
    info = data["info"]
    season = season_year(info["season"])
    date = info["dates"][0]
    team1, team2 = (clean_team(t) for t in info["teams"])
    outcome = info.get("outcome", {})
    winner = outcome.get("winner") or outcome.get("eliminator")
    if outcome.get("result") == "tie":
        result = "tie (super over)"
    elif outcome.get("result") == "no result":
        result = "no result"
    else:
        result = "win"
    by = outcome.get("by", {})
    margin_type = "runs" if "runs" in by else "wickets" if "wickets" in by else None
    margin = by.get("runs", by.get("wickets"))

    innings_totals, innings_wickets, batting_first = [], [], None
    delivery_rows = []
    for innings_no, innings in enumerate(data.get("innings", []), start=1):
        batting_team = clean_team(innings["team"])
        bowling_team = team2 if batting_team == team1 else team1
        if innings_no == 1:
            batting_first = batting_team
        total_runs = total_wickets = 0
        for over in innings.get("overs", []):
            over_number = over["over"] + 1  # Cricsheet overs are 0-based
            for ball_no, d in enumerate(over["deliveries"], start=1):
                extras = d.get("extras", {})
                extra_type = next(iter(extras), None)
                wickets = d.get("wickets", [])
                dismissal = wickets[0] if wickets else {}
                total_runs += d["runs"]["total"]
                total_wickets += len(wickets)
                delivery_rows.append({
                    "match_id": match_id,
                    "season": season,
                    "date": date,
                    "innings": innings_no,
                    "batting_team": batting_team,
                    "bowling_team": bowling_team,
                    "over_number": over_number,
                    "ball_in_over": ball_no,
                    "phase": phase(over_number),
                    "batter": d["batter"],
                    "bowler": d["bowler"],
                    "non_striker": d.get("non_striker"),
                    "batter_runs": d["runs"]["batter"],
                    "extras_runs": d["runs"]["extras"],
                    "total_runs": d["runs"]["total"],
                    "extra_type": extra_type,
                    "is_wicket": 1 if wickets else 0,
                    "dismissal_kind": dismissal.get("kind"),
                    "player_dismissed": dismissal.get("player_out"),
                    "bowler_wicket": 1 if dismissal.get("kind") in BOWLER_WICKET_KINDS else 0,
                    "is_boundary": 1 if d["runs"]["batter"] == 4 else 0,
                    "is_six": 1 if d["runs"]["batter"] == 6 else 0,
                    "is_dot": 1 if d["runs"]["total"] == 0 else 0,
                    "legal_ball": 0 if extra_type in ("wides", "noballs") else 1,
                    "ball_faced": 0 if extra_type == "wides" else 1,
                    # Runs charged to the bowler exclude byes/leg-byes/penalty
                    "bowler_runs": d["runs"]["batter"]
                    + extras.get("wides", 0) + extras.get("noballs", 0),
                })
        innings_totals.append(total_runs)
        innings_wickets.append(total_wickets)

    toss = info.get("toss", {})
    match_row = {
        "match_id": match_id,
        "season": season,
        "date": date,
        "city": info.get("city"),
        "venue": info.get("venue"),
        "stage": info.get("event", {}).get("stage", "League"),
        "team1": team1,
        "team2": team2,
        "toss_winner": clean_team(toss["winner"]) if toss.get("winner") else None,
        "toss_decision": toss.get("decision"),
        "batting_first": batting_first,
        "winner": clean_team(winner) if winner else None,
        "result": result,
        "margin_type": margin_type,
        "margin": margin,
        "method": outcome.get("method"),  # e.g. D/L for rain-shortened games
        "player_of_match": (info.get("player_of_match") or [None])[0],
        "innings1_runs": innings_totals[0] if len(innings_totals) > 0 else None,
        "innings1_wickets": innings_wickets[0] if len(innings_wickets) > 0 else None,
        "innings2_runs": innings_totals[1] if len(innings_totals) > 1 else None,
        "innings2_wickets": innings_wickets[1] if len(innings_wickets) > 1 else None,
    }
    return match_row, delivery_rows


def main() -> None:
    matches, deliveries = [], []
    with zipfile.ZipFile(ZIP_PATH) as z:
        names = [n for n in z.namelist() if n.endswith(".json")]
        for name in names:
            data = json.loads(z.read(name))
            match_row, delivery_rows = parse_match(Path(name).stem, data)
            matches.append(match_row)
            deliveries.extend(delivery_rows)

    matches_df = (pd.DataFrame(matches)
                  .sort_values(["date", "match_id"]).reset_index(drop=True))
    deliveries_df = (pd.DataFrame(deliveries)
                     .sort_values(["date", "match_id", "innings",
                                   "over_number", "ball_in_over"])
                     .reset_index(drop=True))
    matches_df.to_csv(MATCHES_PATH, index=False)
    deliveries_df.to_csv(DELIVERIES_PATH, index=False)
    print(f"Matches written:    {MATCHES_PATH}  ({len(matches_df):,} matches, "
          f"{matches_df['season'].min()}-{matches_df['season'].max()})")
    print(f"Deliveries written: {DELIVERIES_PATH}  ({len(deliveries_df):,} balls)")


if __name__ == "__main__":
    main()
