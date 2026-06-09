"""ETL: Ames housing sales."""
import json

import pandas as pd

from config import REPO_DATA

CSV_SOURCE = REPO_DATA / "AmesHousing2.csv"


def _upsert_dim_date(conn, year: int, month: int) -> int:
    date_str = f"{year}-{month:02d}-01"
    row = conn.execute("SELECT date_id FROM dim_date WHERE date = ?", (date_str,)).fetchone()
    if row:
        return row[0]
    quarter = (month - 1) // 3 + 1
    conn.execute(
        """INSERT INTO dim_date (date, year, quarter, month, week)
           VALUES (?, ?, ?, ?, 1)""",
        (date_str, year, quarter, month),
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def _upsert_dim_location(conn, neighborhood: str) -> int:
    row = conn.execute(
        "SELECT location_id FROM dim_location WHERE city = ? AND state = 'IA'",
        (neighborhood,),
    ).fetchone()
    if row:
        return row[0]
    conn.execute(
        """INSERT INTO dim_location (country, region, state, city)
           VALUES ('US', 'Midwest', 'IA', ?)""",
        (neighborhood,),
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def run(conn):
    df = pd.read_csv(CSV_SOURCE)

    for _, row in df.iterrows():
        nbhd = str(row["Neighborhood"])
        loc_id = _upsert_dim_location(conn, nbhd)
        date_id = _upsert_dim_date(conn, int(row["Yr Sold"]), int(row["Mo Sold"]))
        attrs = json.dumps(
            {
                "overall_qual": int(row["Overall Qual"]),
                "gr_liv_area": float(row["Gr Liv Area"]),
            }
        )
        conn.execute(
            """INSERT INTO fact_events
               (case_key, date_id, location_id, category, department, metric_1, metric_2, metric_3, attrs_json)
               VALUES ('housing', ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                date_id,
                loc_id,
                str(row["Bldg Type"]),
                str(row["Sale Condition"]),
                float(row["SalePrice"]),
                float(row["Gr Liv Area"]),
                float(row["Overall Qual"]),
                attrs,
            ),
        )
