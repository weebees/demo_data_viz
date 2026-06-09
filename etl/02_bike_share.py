"""ETL: Capital bike share hourly data."""
import json
from pathlib import Path

import pandas as pd

from config import REPO_DATA

CSV_SOURCE = REPO_DATA / "capital-bike-sharing-hour.csv"
MAX_ROWS = 8000


def _upsert_dim_date(conn, date_str: str) -> int:
    row = conn.execute("SELECT date_id FROM dim_date WHERE date = ?", (date_str,)).fetchone()
    if row:
        return row[0]
    year, month = int(date_str[:4]), int(date_str[5:7])
    quarter = (month - 1) // 3 + 1
    conn.execute(
        """INSERT INTO dim_date (date, year, quarter, month, week)
           VALUES (?, ?, ?, ?, 1)""",
        (date_str, year, quarter, month),
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def _get_dc_location(conn) -> int:
    row = conn.execute(
        "SELECT location_id FROM dim_location WHERE city = 'Washington' AND state = 'DC'"
    ).fetchone()
    if row:
        return row[0]
    conn.execute(
        """INSERT INTO dim_location (country, region, state, city)
           VALUES ('US', 'South', 'DC', 'Washington')"""
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def run(conn):
    df = pd.read_csv(CSV_SOURCE, nrows=MAX_ROWS)
    loc_id = _get_dc_location(conn)
    season_map = {1: "Spring", 2: "Summer", 3: "Fall", 4: "Winter"}

    for _, row in df.iterrows():
        date_str = str(row["dteday"])[:10]
        date_id = _upsert_dim_date(conn, date_str)
        season = season_map.get(int(row["season"]), "Unknown")
        hour = int(row["hr"])
        attrs = json.dumps({"hour": hour, "temp": float(row["temp"])})
        conn.execute(
            """INSERT INTO fact_events
               (case_key, date_id, location_id, category, department, metric_1, metric_2, metric_3, attrs_json)
               VALUES ('bike_share', ?, ?, ?, 'Operations', ?, ?, ?, ?)""",
            (
                date_id,
                loc_id,
                season,
                float(row["cnt"]),
                float(row["casual"]),
                float(row["registered"]),
                attrs,
            ),
        )
