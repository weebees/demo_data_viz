"""ETL: JOLTS job openings + UNRATE unemployment."""
import json
from datetime import date

import pandas as pd

from config import REPO_DATA

JOLTS_CSV = REPO_DATA / "JTU510000000000000JOL.csv"
UNRATE_CSV = REPO_DATA / "UNRATE.csv"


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


def _national_location(conn) -> int:
    row = conn.execute(
        "SELECT location_id FROM dim_location WHERE city = 'National'"
    ).fetchone()
    if row:
        return row[0]
    conn.execute(
        """INSERT INTO dim_location (country, region, state, city)
           VALUES ('US', 'National', 'US', 'National')"""
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def run(conn):
    jolts = pd.read_csv(JOLTS_CSV)
    unrate = pd.read_csv(UNRATE_CSV)
    unrate["observation_date"] = pd.to_datetime(unrate["observation_date"])
    unrate = unrate[unrate["observation_date"] >= "2014-01-01"]
    unrate_map = {
        (d.year, d.month): float(v)
        for d, v in zip(unrate["observation_date"], unrate["UNRATE"])
    }

    loc_id = _national_location(conn)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    for _, row in jolts.iterrows():
        year = int(row["Year"])
        for i, mname in enumerate(months, start=1):
            val = row.get(mname)
            if pd.isna(val):
                continue
            date_str = f"{year}-{i:02d}-01"
            date_id = _upsert_dim_date(conn, date_str)
            unemp = unrate_map.get((year, i), 0.0)
            attrs = json.dumps({"series": "JOLTS"})
            conn.execute(
                """INSERT INTO fact_events
                   (case_key, date_id, location_id, category, department, metric_1, metric_2, metric_3, attrs_json)
                   VALUES ('labor_market', ?, ?, 'Macro', 'Labor', ?, ?, 0, ?)""",
                (date_id, loc_id, float(val), unemp, attrs),
            )
