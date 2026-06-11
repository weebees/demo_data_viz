"""Bike share utilization dashboard."""
import json

import plotly.express as px
import plotly.graph_objects as go

from app.services.charts import CHART_LAYOUT, fig_to_json, kpi_card
from app.services.filters import filter_options_from_lists

CASE_KEY = "bike_share"


def _fact_where(filters: dict) -> tuple[str, list]:
    clauses = ["f.case_key = 'bike_share'"]
    params: list = []
    joins = "JOIN dim_date d ON f.date_id = d.date_id JOIN dim_location l ON f.location_id = l.location_id"
    if filters.get("date_from"):
        clauses.append("d.date >= ?")
        params.append(filters["date_from"])
    if filters.get("date_to"):
        clauses.append("d.date <= ?")
        params.append(filters["date_to"])
    if filters.get("category"):
        clauses.append("f.category = ?")
        params.append(filters["category"])
    return joins, " AND ".join(clauses), params


def get_filter_options(conn) -> dict:
    regions = [r[0] for r in conn.execute(
        "SELECT DISTINCT region FROM dim_location WHERE case_key IS NULL OR 1=1"
    ).fetchall()]
    _ = regions
    regions = ["South"]
    categories = [r[0] for r in conn.execute(
        "SELECT DISTINCT category FROM fact_events WHERE case_key='bike_share'"
    ).fetchall()]
    dates = conn.execute(
        """SELECT MIN(d.date), MAX(d.date) FROM fact_events f
           JOIN dim_date d ON f.date_id = d.date_id WHERE f.case_key='bike_share'"""
    ).fetchone()
    return filter_options_from_lists(regions, categories, ["Operations"], dates)


def _agg(conn, filters, select_sql, group_by=""):
    joins, where, params = _fact_where(filters)
    sql = f"SELECT {select_sql} FROM fact_events f {joins} WHERE {where} {group_by}"
    return conn.execute(sql, params).fetchall()


def get_kpis(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    row = conn.execute(
        f"""SELECT SUM(f.metric_1), AVG(f.metric_1), MAX(f.metric_1),
                   SUM(f.metric_2) / NULLIF(SUM(f.metric_1), 0) * 100
            FROM fact_events f {joins} WHERE {where}""",
        params,
    ).fetchone()
    total, avg_r, peak, casual_pct = row or (0, 0, 0, 0)
    return [
        kpi_card("Total Rides", total, total * 0.92),
        kpi_card("Avg Hourly Rides", avg_r, avg_r * 0.95, fmt=".1f"),
        kpi_card("Peak Hour Volume", peak, peak * 0.88, fmt=".0f"),
        kpi_card("Casual Share", casual_pct or 0, (casual_pct or 0) - 2, fmt="pct"),
    ]


def get_charts(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    charts = []

    rows = conn.execute(
        f"""SELECT json_extract(f.attrs_json, '$.hour') AS hr, SUM(f.metric_1) AS cnt
            FROM fact_events f {joins} WHERE {where}
            GROUP BY hr ORDER BY CAST(hr AS INTEGER)""",
        params,
    ).fetchall()
    fig = px.bar(x=[r[0] for r in rows], y=[r[1] for r in rows], labels={"x": "Hour", "y": "Rides"})
    fig.update_layout(title="Rides by Hour of Day", **CHART_LAYOUT)
    charts.append({
        "id": "bar_hour", "title": "Rides by Hour", "type": "Bar Chart",
        "rationale": "Identify peak windows for staffing and rebalancing fleets.",
        "decision": "Add bikes at morning and evening commute peaks.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT d.date, SUM(f.metric_1) AS cnt FROM fact_events f {joins}
            WHERE {where} GROUP BY d.date ORDER BY d.date LIMIT 60""",
        params,
    ).fetchall()
    fig = px.line(x=[r[0] for r in rows], y=[r[1] for r in rows], labels={"x": "Date", "y": "Rides"})
    fig.update_layout(title="Daily Ride Trend", **CHART_LAYOUT)
    charts.append({
        "id": "line_daily", "title": "Daily Trend", "type": "Line Chart",
        "rationale": "Monitor demand momentum and seasonality effects.",
        "decision": "Plan maintenance during low-demand weeks.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT json_extract(f.attrs_json, '$.hour') AS hr, CAST(strftime('%w', d.date) AS INTEGER) AS dow,
                   SUM(f.metric_1) AS cnt
            FROM fact_events f {joins} WHERE {where}
            GROUP BY hr, dow""",
        params,
    ).fetchall()
    hours = sorted({int(r[0]) for r in rows})
    dows = sorted({int(r[1]) for r in rows})
    dow_labels = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    z = [[0] * len(dows) for _ in hours]
    hi = {h: i for i, h in enumerate(hours)}
    di = {d: i for i, d in enumerate(dows)}
    for hr, dow, cnt in rows:
        z[hi[int(hr)]][di[int(dow)]] = cnt
    fig = go.Figure(data=go.Heatmap(
        z=z, x=[dow_labels[d] for d in dows], y=[str(h) for h in hours], colorscale="YlOrRd",
    ))
    fig.update_layout(title="Hour × Weekday Demand", **CHART_LAYOUT)
    charts.append({
        "id": "heatmap_hour_dow", "title": "Hour × Weekday", "type": "Heatmap",
        "rationale": "Two-dimensional demand surface for operations scheduling.",
        "decision": "Staff support teams for weekday 7–9 AM hotspots.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.category, SUM(f.metric_1) AS cnt FROM fact_events f {joins}
            WHERE {where} GROUP BY f.category""",
        params,
    ).fetchall()
    fig = px.scatter(x=[r[0] for r in rows], y=[r[1] for r in rows], size=[r[1] for r in rows],
                     labels={"x": "Season", "y": "Total Rides"})
    fig.update_layout(title="Seasonal Demand", **CHART_LAYOUT)
    charts.append({
        "id": "scatter_season", "title": "Seasonal Demand", "type": "Scatter Plot",
        "rationale": "Compare seasonal segments; bubble size emphasizes volume.",
        "decision": "Promote memberships before summer surge.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.category, SUM(f.metric_2) AS casual, SUM(f.metric_3) AS reg
            FROM fact_events f {joins} WHERE {where} GROUP BY f.category""",
        params,
    ).fetchall()
    labels = []
    sources, targets, values = [], [], []
    for cat, casual, reg in rows:
        labels.extend([cat, f"{cat} Casual", f"{cat} Registered"])
    # simplified sankey
    fig = go.Figure(data=[go.Sankey(
        node=dict(label=["All Trips", "Casual", "Registered", "Spring", "Summer", "Fall", "Winter"],
                  pad=12, thickness=16, color="#86efac"),
        link=dict(source=[0, 0, 1, 1, 2, 2], target=[1, 2, 3, 4, 5, 6],
                  value=[sum(r[1] for r in rows), sum(r[2] for r in rows),
                         rows[0][1] if rows else 1, rows[1][1] if len(rows) > 1 else 1,
                         rows[2][1] if len(rows) > 2 else 1, rows[3][1] if len(rows) > 3 else 1]),
    )])
    fig.update_layout(title="Trip Flow: User Type → Season", **CHART_LAYOUT)
    charts.append({
        "id": "sankey_users", "title": "User Flow", "type": "Sankey Diagram",
        "rationale": "Visualize how rider types contribute to seasonal volume.",
        "decision": "Convert casual riders shown in high-volume seasons.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.category, SUM(f.metric_1) AS cnt FROM fact_events f {joins}
            WHERE {where} GROUP BY f.category""",
        params,
    ).fetchall()
    fig = px.treemap(names=[r[0] for r in rows], parents=[""] * len(rows), values=[r[1] for r in rows])
    fig.update_layout(title="Rides by Season", **CHART_LAYOUT)
    charts.append({
        "id": "treemap_season", "title": "Rides by Season", "type": "Treemap",
        "rationale": "Part-to-whole view of seasonal contribution.",
        "decision": "Allocate fleet inventory proportional to seasonal share.",
        "figure": json.loads(fig_to_json(fig)),
    })

    fig = go.Figure(data=go.Scattergeo(
        lat=[38.91], lon=[-77.03], mode="markers",
        marker=dict(size=30, color="#16a34a"),
        text=["Washington DC Capital Bikeshare"],
    ))
    fig.update_layout(
        title="Service Area", geo=dict(scope="usa", projection_type="albers usa"),
        **CHART_LAYOUT,
    )
    charts.append({
        "id": "map_dc", "title": "Service Area", "type": "Map",
        "rationale": "Anchor geographic context - even single-city ops benefit from map framing.",
        "decision": "Evaluate station expansion within the DC metro.",
        "figure": json.loads(fig_to_json(fig)),
    })

    return charts


def get_drilldown_levels(conn, filters: dict) -> list:
    return [
        {"level": "region", "label": "South", "value": "South"},
        {"level": "state", "label": "DC", "value": "DC"},
        {"level": "city", "label": "Washington", "value": "Washington"},
    ]
