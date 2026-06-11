"""Housing market valuation dashboard."""
import json

import plotly.express as px
import plotly.graph_objects as go

from app.services.charts import CHART_LAYOUT, fig_to_json, kpi_card
from app.services.filters import filter_options_from_lists

CASE_KEY = "housing"


def _fact_where(filters: dict) -> tuple[str, str, list]:
    clauses = ["f.case_key = 'housing'"]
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
    if filters.get("department"):
        clauses.append("f.department = ?")
        params.append(filters["department"])
    if filters.get("location_value"):
        clauses.append("l.city = ?")
        params.append(filters["location_value"])
    return joins, " AND ".join(clauses), params


def get_filter_options(conn) -> dict:
    regions = ["Midwest"]
    categories = [r[0] for r in conn.execute(
        "SELECT DISTINCT category FROM fact_events WHERE case_key='housing'"
    ).fetchall()]
    departments = [r[0] for r in conn.execute(
        "SELECT DISTINCT department FROM fact_events WHERE case_key='housing'"
    ).fetchall()]
    dates = conn.execute(
        """SELECT MIN(d.date), MAX(d.date) FROM fact_events f
           JOIN dim_date d ON f.date_id = d.date_id WHERE f.case_key='housing'"""
    ).fetchone()
    return filter_options_from_lists(regions, categories, departments, dates)


def get_kpis(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    row = conn.execute(
        f"""SELECT AVG(f.metric_1), AVG(f.metric_1), AVG(f.metric_2), COUNT(*)
            FROM fact_events f {joins} WHERE {where}""",
        params,
    ).fetchone()
    avg_p, _, avg_area, cnt = row or (0, 0, 0, 0)
    return [
        kpi_card("Avg Sale Price", avg_p, avg_p * 0.98, fmt="currency"),
        kpi_card("Median Price (est.)", avg_p, avg_p * 0.99, fmt="currency"),
        kpi_card("Avg Living Area", avg_area, avg_area, fmt=".0f", suffix=" sf"),
        kpi_card("Homes Sold", cnt, cnt * 0.95),
    ]


def get_charts(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    charts = []

    rows = conn.execute(
        f"""SELECT l.city, AVG(f.metric_1) AS price FROM fact_events f {joins}
            WHERE {where} GROUP BY l.city ORDER BY price DESC LIMIT 15""",
        params,
    ).fetchall()
    fig = px.bar(x=[r[0] for r in rows], y=[r[1] for r in rows], labels={"x": "Neighborhood", "y": "Avg Price ($)"})
    fig.update_layout(title="Average Price by Neighborhood", **CHART_LAYOUT)
    charts.append({
        "id": "bar_nbhd", "title": "Price by Neighborhood", "type": "Bar Chart",
        "rationale": "Rank neighborhoods for investment and appraisal benchmarks.",
        "decision": "Prioritize acquisitions in undervalued neighborhoods.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT d.date, AVG(f.metric_1) AS price FROM fact_events f {joins}
            WHERE {where} GROUP BY d.date ORDER BY d.date""",
        params,
    ).fetchall()
    fig = px.line(x=[r[0] for r in rows], y=[r[1] for r in rows], markers=True, labels={"x": "Month", "y": "Avg Price"})
    fig.update_layout(title="Price Trend Over Time", **CHART_LAYOUT)
    charts.append({
        "id": "line_price", "title": "Price Trend", "type": "Line Chart",
        "rationale": "Track market momentum for timing buy/sell decisions.",
        "decision": "Delay listings if trend shows softening.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT CAST(f.metric_3 AS INTEGER) AS qual, f.category, AVG(f.metric_1) AS price
            FROM fact_events f {joins} WHERE {where}
            GROUP BY qual, f.category LIMIT 100""",
        params,
    ).fetchall()
    quals = sorted({r[0] for r in rows})
    cats = sorted({r[1] for r in rows})
    z = [[0] * len(cats) for _ in quals]
    qi = {q: i for i, q in enumerate(quals)}
    ci = {c: i for i, c in enumerate(cats)}
    for qual, cat, price in rows:
        z[qi[qual]][ci[cat]] = price
    fig = go.Figure(data=go.Heatmap(z=z, x=cats, y=[str(q) for q in quals], colorscale="Greens"))
    fig.update_layout(title="Quality × Building Type Prices", **CHART_LAYOUT)
    charts.append({
        "id": "heatmap_qual", "title": "Quality Heatmap", "type": "Heatmap",
        "rationale": "Cross quality grades with building types to find premium cells.",
        "decision": "Renovate to quality tiers with highest price lift.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.metric_2 AS area, f.metric_1 AS price FROM fact_events f {joins}
            WHERE {where} LIMIT 400""",
        params,
    ).fetchall()
    fig = px.scatter(x=[r[0] for r in rows], y=[r[1] for r in rows], opacity=0.4,
                     labels={"x": "Living Area (sf)", "y": "Sale Price ($)"})
    fig.update_layout(title="Living Area vs Sale Price", **CHART_LAYOUT)
    charts.append({
        "id": "scatter_area", "title": "Area vs Price", "type": "Scatter Plot",
        "rationale": "Classic hedonic relationship - size explains much of price variance.",
        "decision": "Flag listings above trend line as overpriced.",
        "figure": json.loads(fig_to_json(fig)),
    })

    fig = go.Figure(data=go.Scattergeo(
        lat=[42.03], lon=[-93.63], mode="markers",
        marker=dict(size=20, color="#b45309"),
        text=["Ames, IA Housing Market"],
    ))
    fig.update_layout(title="Market Geography", geo=dict(scope="usa", projection_type="albers usa"), **CHART_LAYOUT)
    charts.append({
        "id": "map_ames", "title": "Market Map", "type": "Map",
        "rationale": "Geographic anchor for a neighborhood-level market study.",
        "decision": "Compare Ames trends to regional Midwest benchmarks.",
        "figure": json.loads(fig_to_json(fig)),
    })

    fig = go.Figure(data=[go.Sankey(
        node=dict(label=["Buyer", "Listing", "Inspection", "Financing", "Closed Sale"],
                  pad=12, thickness=16, color="#fcd34d"),
        link=dict(source=[0, 1, 2, 3], target=[1, 2, 3, 4], value=[100, 85, 80, 75]),
    )])
    fig.update_layout(title="Buyer Journey Flow", **CHART_LAYOUT)
    charts.append({
        "id": "sankey_buyer", "title": "Buyer Journey", "type": "Sankey Diagram",
        "rationale": "Illustrate conversion drop-off through the purchase funnel.",
        "decision": "Reduce friction at stages with largest attrition.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT l.city, SUM(f.metric_1) AS total FROM fact_events f {joins}
            WHERE {where} GROUP BY l.city ORDER BY total DESC LIMIT 20""",
        params,
    ).fetchall()
    fig = px.treemap(names=[r[0] for r in rows], parents=[""] * len(rows), values=[r[1] for r in rows])
    fig.update_layout(title="Sale Value by Neighborhood", **CHART_LAYOUT)
    charts.append({
        "id": "treemap_nbhd", "title": "Neighborhood Treemap", "type": "Treemap",
        "rationale": "Part-to-whole view of total sale value concentration.",
        "decision": "Focus redevelopment where value concentration is highest.",
        "figure": json.loads(fig_to_json(fig)),
    })

    return charts


def get_drilldown_levels(conn, filters: dict) -> list:
    rows = conn.execute(
        """SELECT DISTINCT l.city FROM fact_events f
           JOIN dim_location l ON f.location_id = l.location_id
           WHERE f.case_key='housing' ORDER BY l.city LIMIT 20"""
    ).fetchall()
    return [{"level": "city", "label": r[0], "value": r[0]} for r in rows]
