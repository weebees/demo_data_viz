"""ETL: Talent Market Intelligence (M02 case study SQL)."""
import json
from pathlib import Path

from config import REGION_MAP, REPO_DATA

SQL_SOURCE = REPO_DATA / "case_study_cloud_analytics.sql"


def _upsert_dim_date(conn, date_str: str) -> int:
    row = conn.execute("SELECT date_id FROM dim_date WHERE date = ?", (date_str,)).fetchone()
    if row:
        return row[0]
    parts = date_str.split("-")
    year, month = int(parts[0]), int(parts[1])
    quarter = (month - 1) // 3 + 1
    conn.execute(
        """INSERT INTO dim_date (date, year, quarter, month, week)
           VALUES (?, ?, ?, ?, 1)""",
        (date_str, year, quarter, month),
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def _upsert_dim_location(conn, state: str, city: str) -> int:
    region = REGION_MAP.get(state, "Other")
    row = conn.execute(
        "SELECT location_id FROM dim_location WHERE state = ? AND city = ?",
        (state, city),
    ).fetchone()
    if row:
        return row[0]
    conn.execute(
        """INSERT INTO dim_location (country, region, state, city)
           VALUES ('US', ?, ?, ?)""",
        (region, state, city),
    )
    return conn.execute("SELECT last_insert_rowid()").fetchone()[0]


def run(conn):
    sql = SQL_SOURCE.read_text(encoding="utf-8")
    staging_sql = sql.split("-- Dimensional views")[0]
    conn.executescript(staging_sql)

    rows = conn.execute(
        """
        SELECT j.posted, l.state_name, l.city_name, i.occupation_group,
               j.posting_domain, j.remote_type_name, j.normalized_salary, c.company_name
        FROM job_postings j
        JOIN locations l ON j.location_id = l.location_id
        JOIN industries i ON j.industry_id = i.industry_id
        JOIN companies c ON j.company_id = c.company_id
        """
    ).fetchall()

    for posted, state, city, occ_group, domain, remote, salary, company in rows:
        date_id = _upsert_dim_date(conn, posted[:10] if posted else "2024-01-01")
        loc_id = _upsert_dim_location(conn, state or "Unknown", city or "Unknown")
        attrs = json.dumps(
            {"remote_type": remote, "company": company, "domain": domain}
        )
        conn.execute(
            """INSERT INTO fact_events
               (case_key, date_id, location_id, category, department, metric_1, metric_2, metric_3, attrs_json)
               VALUES ('talent_market', ?, ?, ?, ?, 1, ?, 0, ?)""",
            (date_id, loc_id, domain, occ_group, salary or 0, attrs),
        )
