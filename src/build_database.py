"""
Step 3: Load matches + deliveries into a SQLite database using
sql/01_schema.sql. SQLite needs no server, which makes it perfect for a
portfolio project; the SQL transfers almost unchanged to MySQL/Postgres.
"""

import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "ipl.db"
SCHEMA_PATH = ROOT / "sql" / "01_schema.sql"


def main() -> None:
    matches = pd.read_csv(ROOT / "data" / "matches.csv")
    deliveries = pd.read_csv(ROOT / "data" / "deliveries.csv")
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA_PATH.read_text())
    matches.to_sql("matches", conn, if_exists="append", index=False)
    deliveries.to_sql("deliveries", conn, if_exists="append", index=False)
    m = conn.execute("SELECT COUNT(*) FROM matches").fetchone()[0]
    d = conn.execute("SELECT COUNT(*) FROM deliveries").fetchone()[0]
    conn.commit()
    conn.close()
    print(f"Database written: {DB_PATH}  ({m:,} matches, {d:,} deliveries)")


if __name__ == "__main__":
    main()
