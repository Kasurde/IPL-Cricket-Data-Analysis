/*
  IPL Cricket Data Analysis — Power Query (M) snippets
  ------------------------------------------------------
  Easiest path: Home > Get data > Text/CSV, load data/matches.csv and
  data/deliveries.csv, and let Power BI detect types. The queries below
  are the explicit, reproducible version: Home > Transform data >
  New Source > Blank Query, then paste into the Advanced Editor.
  Change FolderPath to wherever you cloned this project.
*/

// ---------- matches ----------
let
    FolderPath = "C:\Users\YourName\ipl-cricket-data-analysis\data\",
    Source = Csv.Document(
        File.Contents(FolderPath & "matches.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"match_id", type text}, {"season", Int64.Type}, {"date", type date},
        {"city", type text}, {"venue", type text}, {"stage", type text},
        {"team1", type text}, {"team2", type text},
        {"toss_winner", type text}, {"toss_decision", type text},
        {"batting_first", type text}, {"winner", type text},
        {"result", type text}, {"margin_type", type text},
        {"margin", type number}, {"method", type text},
        {"player_of_match", type text},
        {"innings1_runs", Int64.Type}, {"innings1_wickets", Int64.Type},
        {"innings2_runs", Int64.Type}, {"innings2_wickets", Int64.Type}
    })
in
    Typed

// ---------- deliveries ----------
/*
let
    FolderPath = "C:\Users\YourName\ipl-cricket-data-analysis\data\",
    Source = Csv.Document(
        File.Contents(FolderPath & "deliveries.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(PromotedHeaders, {
        {"match_id", type text}, {"season", Int64.Type}, {"date", type date},
        {"innings", Int64.Type}, {"batting_team", type text},
        {"bowling_team", type text}, {"over_number", Int64.Type},
        {"ball_in_over", Int64.Type}, {"phase", type text},
        {"batter", type text}, {"bowler", type text},
        {"non_striker", type text}, {"batter_runs", Int64.Type},
        {"extras_runs", Int64.Type}, {"total_runs", Int64.Type},
        {"extra_type", type text}, {"is_wicket", Int64.Type},
        {"dismissal_kind", type text}, {"player_dismissed", type text},
        {"bowler_wicket", Int64.Type}, {"is_boundary", Int64.Type},
        {"is_six", Int64.Type}, {"is_dot", Int64.Type},
        {"legal_ball", Int64.Type}, {"ball_faced", Int64.Type},
        {"bowler_runs", Int64.Type}
    }),
    // Optional: exclude Super Overs at load time instead of in every measure.
    // (Measures in measures.dax already filter innings <= 2, so this is
    // only needed if you want a smaller model.)
    // Filtered = Table.SelectRows(Typed, each [innings] <= 2)
    Result = Typed
in
    Result
*/
