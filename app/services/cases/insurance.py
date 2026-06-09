"""Insurance pricing analytics dashboard."""
import json

import plotly.express as px
import plotly.graph_objects as go

from app.services.charts import CHART_LAYOUT, fig_to_json, kpi_card
from app.services.filters import filter_options_from_lists

CASE_KEY = "insurance"


def _fact_where(filters: dict) -> tuple[str, str, list]:
    clauses = ["f.case_key = 'insurance'"]
    params: list = []
    joins = "JOIN dim_date d ON f.date_id = d.date_id JOIN dim_location l ON f.location_id = l.location_id"
    if filters.get("region"):
        clauses.append("l.region = ?")
        params.append(filters["region"])
    if filters.get("category"):
        clauses.append("f.category = ?")
        params.append(filters["category"])
    if filters.get("department"):
        clauses.append("f.department = ?")
        params.append(filters["department"])
    return joins, " AND ".join(clauses), params


def get_filter_options(conn) -> dict:
    regions = [r[0] for r in conn.execute(
        "SELECT DISTINCT region FROM dim_location WHERE region != 'National'"
    ).fetchall()]
    categories = [r[0] for r in conn.execute(
        "SELECT DISTINCT category FROM fact_events WHERE case_key='insurance'"
    ).fetchall()]
    departments = [r[0] for r in conn.execute(
        "SELECT DISTINCT department FROM fact_events WHERE case_key='insurance'"
    ).fetchall()]
    return filter_options_from_lists(regions, categories, departments, ("2013-01-01", "2013-01-01"))


def get_kpis(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    row = conn.execute(
        f"""SELECT AVG(f.metric_1), MAX(f.metric_1),
                   100.0 * SUM(CASE WHEN f.department='Smoker' THEN 1 ELSE 0 END) / COUNT(*),
                   AVG(f.metric_2)
            FROM fact_events f {joins} WHERE {where}""",
        params,
    ).fetchone()
    avg_c, max_c, smoker_pct, avg_age = row or (0, 0, 0, 0)
    return [
        kpi_card("Avg Annual Charge", avg_c, avg_c * 0.97, fmt="currency"),
        kpi_card("Max Charge", max_c, max_c * 0.99, fmt="currency"),
        kpi_card("Smoker Rate", smoker_pct, smoker_pct - 1, fmt="pct"),
        kpi_card("Avg Age", avg_age, avg_age, fmt=".1f"),
    ]


def get_charts(conn, filters: dict) -> list:
    joins, where, params = _fact_where(filters)
    charts = []

    rows = conn.execute(
        f"""SELECT l.region, AVG(f.metric_1) AS avg_c FROM fact_events f {joins}
            WHERE {where} GROUP BY l.region ORDER BY avg_c DESC""",
        params,
    ).fetchall()
    fig = px.bar(x=[r[0] for r in rows], y=[r[1] for r in rows], labels={"x": "Region", "y": "Avg Charge ($)"})
    fig.update_layout(title="Average Charge by Region", **CHART_LAYOUT)
    charts.append({
        "id": "bar_region", "title": "Avg Charge by Region", "type": "Bar Chart",
        "rationale": "Compare cost levels across segments for pricing strategy.",
        "decision": "Adjust regional rate tables where averages exceed targets.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.department, AVG(f.metric_1) AS avg_c FROM fact_events f {joins}
            WHERE {where} GROUP BY f.department""",
        params,
    ).fetchall()
    fig = px.bar(x=[r[0] for r in rows], y=[r[1] for r in rows], labels={"x": "Smoker Status", "y": "Avg Charge ($)"})
    fig.update_layout(title="Smoker vs Non-Smoker Charges", **CHART_LAYOUT)
    charts.append({
        "id": "bar_smoker", "title": "Smoker Premium", "type": "Bar Chart",
        "rationale": "Quantify risk surcharge effectiveness.",
        "decision": "Validate smoker pricing against loss ratios.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT CAST(f.metric_2 AS INTEGER) AS age_band,
                   f.department, AVG(f.metric_1) AS avg_c
            FROM fact_events f {joins} WHERE {where}
            GROUP BY age_band, f.department""",
        params,
    ).fetchall()
    smokers = sorted({r[1] for r in rows})
    ages = sorted({r[0] for r in rows})
    z = [[0] * len(smokers) for _ in ages]
    ai = {a: i for i, a in enumerate(ages)}
    si = {s: i for i, s in enumerate(smokers)}
    for age, dept, avg_c in rows:
        z[ai[age]][si[dept]] = avg_c
    fig = go.Figure(data=go.Heatmap(z=z, x=smokers, y=[str(a) for a in ages], colorscale="Reds"))
    fig.update_layout(title="Age × Smoker Status Charges", **CHART_LAYOUT)
    charts.append({
        "id": "heatmap_age", "title": "Age × Smoker Heatmap", "type": "Heatmap",
        "rationale": "Reveal interaction effects between age and smoking status.",
        "decision": "Refine underwriting rules for high-cost cells.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.metric_2 AS age, json_extract(f.attrs_json, '$.bmi') AS bmi, f.metric_1 AS charge
            FROM fact_events f {joins} WHERE {where} LIMIT 500""",
        params,
    ).fetchall()
    fig = px.scatter(x=[r[0] for r in rows], y=[r[1] for r in rows], size=[r[2] for r in rows],
                     labels={"x": "Age", "y": "BMI"}, opacity=0.5)
    fig.update_layout(title="Age vs BMI (size = charge)", **CHART_LAYOUT)
    charts.append({
        "id": "scatter_bmi", "title": "Age vs BMI", "type": "Scatter Plot",
        "rationale": "Explore continuous risk factors; size encodes cost outcome.",
        "decision": "Flag outlier clusters for manual review.",
        "figure": json.loads(fig_to_json(fig)),
    })

    state_map = {"Texas": "TX", "Florida": "FL", "Oregon": "OR", "New York": "NY"}
    rows = conn.execute(
        f"""SELECT l.state, AVG(f.metric_1) AS avg_c FROM fact_events f {joins}
            WHERE {where} GROUP BY l.state""",
        params,
    ).fetchall()
    fig = go.Figure(data=go.Choropleth(
        locations=[state_map.get(r[0], "TX") for r in rows],
        z=[r[1] for r in rows],
        locationmode="USA-states",
        colorscale="Blues",
        colorbar_title="Avg $",
    ))
    fig.update_layout(title="Regional Charge Map", geo_scope="usa", **CHART_LAYOUT)
    charts.append({
        "id": "map_states", "title": "Regional Charge Map", "type": "Map",
        "rationale": "Choropleth maps communicate geographic pricing disparities instantly.",
        "decision": "Harmonize cross-state pricing where justified by risk.",
        "figure": json.loads(fig_to_json(fig)),
    })

    fig = go.Figure(data=[go.Sankey(
        node=dict(label=["All Policies", "Smoker", "Non-Smoker", "SW", "SE", "NW", "NE"],
                  pad=12, thickness=16, color="#fca5a5"),
        link=dict(source=[0, 0, 1, 2, 1, 2], target=[1, 2, 3, 3, 4, 5],
                  value=[200, 800, 50, 50, 100, 100]),
    )])
    fig.update_layout(title="Policy Flow: Smoker → Region", **CHART_LAYOUT)
    charts.append({
        "id": "sankey_policy", "title": "Policy Flow", "type": "Sankey Diagram",
        "rationale": "Show how risk segments flow into regional portfolios.",
        "decision": "Balance portfolio mix to reduce concentration risk.",
        "figure": json.loads(fig_to_json(fig)),
    })

    rows = conn.execute(
        f"""SELECT f.category, SUM(f.metric_1) AS total FROM fact_events f {joins}
            WHERE {where} GROUP BY f.category""",
        params,
    ).fetchall()
    fig = px.treemap(names=[r[0] for r in rows], parents=[""] * len(rows), values=[r[1] for r in rows])
    fig.update_layout(title="Total Charges by Region Category", **CHART_LAYOUT)
    charts.append({
        "id": "treemap_region", "title": "Charges Treemap", "type": "Treemap",
        "rationale": "Hierarchical view of revenue concentration by region.",
        "decision": "Investigate regions dominating total charge volume.",
        "figure": json.loads(fig_to_json(fig)),
    })

    return charts


def get_drilldown_levels(conn, filters: dict) -> list:
    rows = conn.execute("SELECT DISTINCT region, state FROM dim_location WHERE region != 'National'").fetchall()
    items = [{"level": "region", "label": r[0], "value": r[0]} for r in rows]
    items += [{"level": "state", "label": r[1], "value": r[1]} for r in rows]
    return items
