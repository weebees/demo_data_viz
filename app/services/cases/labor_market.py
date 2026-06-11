"""Labor market pulse - JOLTS + unemployment."""
import json

import plotly.express as px
import plotly.graph_objects as go

from app.services.charts import CHART_LAYOUT, fig_to_json, kpi_card
from app.services.filters import filter_options_from_lists

CASE_KEY = "labor_market"


def _fact_where(filters: dict) -> tuple[str, str, list]:
    clauses = ["f.case_key = 'labor_market'"]
    params: list = []
    joins = "JOIN dim_date d ON f.date_id = d.date_id"
    if filters.get("date_from"):
        clauses.append("d.date >= ?")
        params.append(filters["date_from"])
    if filters.get("date_to"):
        clauses.append("d.date <= ?")
        params.append(filters["date_to"])
    return joins, " AND ".join(clauses), params


def get_filter_options(conn) -> dict:
    dates = conn.execute(
        """SELECT MIN(d.date), MAX(d.date) FROM fact_events f
           JOIN dim_date d ON f.date_id = d.date_id WHERE f.case_key='labor_market'"""
    ).fetchone()
    return filter_options_from_lists(["National"], ["Macro"], ["Labor"], dates)


def get_kpis(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    row = conn.execute(
        f"""SELECT AVG(f.metric_1), AVG(f.metric_2),
                   MAX(f.metric_1), MIN(f.metric_2)
            FROM fact_events f {joins} WHERE {where}""",
        params,
    ).fetchone()
    jolts, unemp, peak_j, min_u = row or (0, 0, 0, 0)
    return [
        kpi_card("Avg Job Openings (K)", jolts, jolts * 0.94, fmt=".0f"),
        kpi_card("Avg Unemployment %", unemp, unemp + 0.2, fmt="pct"),
        kpi_card("Peak Openings", peak_j, peak_j * 0.96, fmt=".0f"),
        kpi_card("Lowest Unemployment", min_u, min_u + 0.1, fmt="pct"),
    ]


def get_charts(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    charts = []

    rows = conn.execute(
        f"""SELECT d.year, AVG(f.metric_1) AS jolts FROM fact_events f {joins}
            WHERE {where} GROUP BY d.year ORDER BY d.year""",
        params,
    ).fetchall()
    fig = px.bar(x=[str(r[0]) for r in rows], y=[r[1] for r in rows], labels={"x": "Year", "y": "Openings (K)"})
    fig.update_layout(title="Average Job Openings by Year", **CHART_LAYOUT)
    charts.append({
        "id": "bar_year", "title": "Openings by Year", "type": "Bar Chart",
        "rationale": "Year-over-year comparison of labor demand strength.",
        "decision": "Adjust workforce planning to multi-year demand cycles.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT d.date, f.metric_1, f.metric_2 FROM fact_events f {joins}
            WHERE {where} ORDER BY d.date""",
        params,
    ).fetchall()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[r[0] for r in rows], y=[r[1] for r in rows], name="JOLTS (K)", line=dict(color="#2563eb")))
    fig.add_trace(go.Scatter(x=[r[0] for r in rows], y=[r[2] for r in rows], name="Unemployment %", yaxis="y2", line=dict(color="#dc2626")))
    fig.update_layout(
        title="Job Openings vs Unemployment",
        yaxis=dict(title="Openings (K)"),
        yaxis2=dict(title="Unemployment %", overlaying="y", side="right"),
        **CHART_LAYOUT,
    )
    charts.append({
        "id": "line_dual", "title": "Openings vs Unemployment", "type": "Line Chart",
        "rationale": "Dual-axis trend reveals labor market tightness (Beveridge curve proxy).",
        "decision": "Signal HR when openings rise while unemployment falls.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT d.month, d.year, AVG(f.metric_1) AS jolts FROM fact_events f {joins}
            WHERE {where} GROUP BY d.year, d.month ORDER BY d.year, d.month""",
        params,
    ).fetchall()
    years = sorted({r[1] for r in rows})
    months = list(range(1, 13))
    z = [[0] * 12 for _ in years]
    yi = {y: i for i, y in enumerate(years)}
    for month, year, jolts in rows:
        if 1 <= month <= 12:
            z[yi[year]][month - 1] = jolts
    fig = go.Figure(data=go.Heatmap(z=z, x=[str(m) for m in months], y=[str(y) for y in years], colorscale="Viridis"))
    fig.update_layout(title="Openings Heatmap (Year × Month)", **CHART_LAYOUT)
    charts.append({
        "id": "heatmap_ym", "title": "Year × Month Heatmap", "type": "Heatmap",
        "rationale": "Seasonal hiring patterns visible across calendar grid.",
        "decision": "Front-load recruiting before historically hot months.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.metric_1, f.metric_2 FROM fact_events f {joins} WHERE {where}""",
        params,
    ).fetchall()
    fig = px.scatter(x=[r[0] for r in rows], y=[r[1] for r in rows],
                     labels={"x": "Openings (K)", "y": "Unemployment %"}, opacity=0.6)
    fig.update_layout(title="Openings vs Unemployment Scatter", **CHART_LAYOUT)
    charts.append({
        "id": "scatter_beveridge", "title": "Beveridge Proxy", "type": "Scatter Plot",
        "rationale": "Each point is a month - correlation shows labor market equilibrium shifts.",
        "decision": "Brief executives when scatter drifts from historical band.",
        "figure": json.loads(fig_to_json(fig)),
    })

    fig = go.Figure(data=go.Scattergeo(
        lat=[39.8], lon=[-98.6], mode="markers",
        marker=dict(size=25, color="#7c3aed"),
        text=["US National Labor Market"],
    ))
    fig.update_layout(title="National Scope", geo=dict(scope="usa", projection_type="albers usa"), **CHART_LAYOUT)
    charts.append({
        "id": "map_us", "title": "National Scope", "type": "Map",
        "rationale": "Macro indicators are national - map frames geographic scope of analysis.",
        "decision": "Drill to regional data in extended versions of this dashboard.",
        "figure": json.loads(fig_to_json(fig)),
    })

    fig = go.Figure(data=[go.Sankey(
        node=dict(label=["Economy", "Labor Demand", "Job Openings", "Hiring", "Unemployment Pool"],
                  pad=12, thickness=16, color="#c4b5fd"),
        link=dict(source=[0, 1, 1, 2, 3], target=[1, 2, 4, 3, 4], value=[100, 70, 30, 50, 20]),
    )])
    fig.update_layout(title="Labor Market Flow", **CHART_LAYOUT)
    charts.append({
        "id": "sankey_labor", "title": "Labor Flow", "type": "Sankey Diagram",
        "rationale": "Conceptual flow from economy to hiring outcomes.",
        "decision": "Use in executive briefings to explain macro-to-HR linkage.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT d.year, SUM(f.metric_1) AS total FROM fact_events f {joins}
            WHERE {where} GROUP BY d.year""",
        params,
    ).fetchall()
    fig = px.treemap(names=[str(r[0]) for r in rows], parents=[""] * len(rows), values=[r[1] for r in rows])
    fig.update_layout(title="Openings Share by Year", **CHART_LAYOUT)
    charts.append({
        "id": "treemap_year", "title": "Openings Treemap", "type": "Treemap",
        "rationale": "Show which years dominate cumulative opening volume.",
        "decision": "Contextualize current year against historical share.",
        "figure": json.loads(fig_to_json(fig)),
    })

    return charts


def get_drilldown_levels(conn, filters: dict) -> list:
    return [{"level": "country", "label": "United States", "value": "US"}]
