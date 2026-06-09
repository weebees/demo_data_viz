"""ETL: Insurance pricing dataset."""
import json

import pandas as pd

from config import REPO_DATA

CSV_SOURCE = REPO_DATA / "insurance.csv"

REGION_STATE = {
    "southwest": ("Texas", "Southwest"),
    "southeast": ("Florida", "Southeast"),
    "northwest": ("Oregon", "Northwest"),
    "northeast": ("New York", "Northeast"),
}


def _upsert_dim_date(conn) -> int:
    row = conn.execute("SELECT date_id FROM dim_date WHERE date = '2013-01-01'").fetchone()
    if row:
        return row[0]
    conn.execute(
        """INSERT INTO dim_date (date, year, quarter, month, week)
           VALUES ('2013-01-01', 2013, 1, 1, 1)"""
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def _upsert_dim_location(conn, region: str) -> int:
    state, reg_label = REGION_STATE.get(region, ("Unknown", region))
    row = conn.execute(
        "SELECT location_id FROM dim_location WHERE region = ? AND state = ?",
        (reg_label, state),
    ).fetchone()
    if row:
        return row[0]
    conn.execute(
        """INSERT INTO dim_location (country, region, state, city)
           VALUES ('US', ?, ?, 'Aggregate')""",
        (reg_label, state),
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def run(conn):
    df = pd.read_csv(CSV_SOURCE)
    date_id = _upsert_dim_date(conn)

    for _, row in df.iterrows():
        loc_id = _upsert_dim_location(conn, row["region"])
        dept = "Smoker" if row["smoker"] == "yes" else "Non-Smoker"
        attrs = json.dumps({"sex": row["sex"], "bmi": float(row["bmi"])})
        conn.execute(
            """INSERT INTO fact_events
               (case_key, date_id, location_id, category, department, metric_1, metric_2, metric_3, attrs_json)
               VALUES ('insurance', ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                date_id,
                loc_id,
                row["region"],
                dept,
                float(row["charges"]),
                float(row["age"]),
                float(row["children"]),
                attrs,
            ),
        )
