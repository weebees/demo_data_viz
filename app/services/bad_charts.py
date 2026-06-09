"""Intentionally flawed charts for the 'Look at These Charts' teaching page."""
import json
from pathlib import Path

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import yaml

from config import CONTENT_DIR

BAD_CHARTS_PATH = CONTENT_DIR / "bad_charts.yaml"

_LAYOUT = dict(
    margin=dict(l=50, r=20, t=50, b=50),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#fafafa",
    autosize=True,
    height=380,
)


def _load_meta() -> dict:
    with open(BAD_CHARTS_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _fig_json(fig: go.Figure) -> dict:
    return json.loads(fig.to_json())


def _build_truncated_bar() -> go.Figure:
    states = ["Colorado", "Texas", "Washington", "California", "New York"]
    values = [823, 891, 845, 972, 958]
    colors = ["#e6194b", "#3cb44b", "#ffe119", "#4363d8", "#f58231"]
    fig = go.Figure(go.Bar(x=states, y=values, marker_color=colors))
    fig.update_layout(
        title="Postings by State (problematic)",
        yaxis=dict(title="Postings", range=[800, 1000], gridcolor="#e2e8f0"),
        xaxis=dict(title="State"),
        **_LAYOUT,
    )
    return fig


def _build_line_for_categories() -> go.Figure:
    depts = ["Engineering", "Sales", "Finance", "HR", "Legal", "Operations"]
    salaries = [142, 98, 112, 87, 135, 101]
    fig = go.Figure(
        go.Scatter(
            x=depts,
            y=salaries,
            mode="lines+markers",
            line=dict(color="#dc2626", width=3),
            fill="tozeroy",
            fillcolor="rgba(220,38,38,0.15)",
            marker=dict(size=10),
        )
    )
    fig.update_layout(
        title="Average Salary by Department (problematic)",
        yaxis=dict(title="Avg salary ($K)", gridcolor="#e2e8f0"),
        xaxis=dict(tickangle=-45),
        **_LAYOUT,
    )
    return fig


def _build_pie_overload() -> go.Figure:
    hours = [f"{h}:00" for h in range(12)]
    rides = [820, 760, 710, 680, 890, 1240, 1580, 1420, 980, 870, 790, 740]
    fig = go.Figure(
        go.Pie(
            labels=hours,
            values=rides,
            pull=[0.08 if i in (5, 6, 2) else 0 for i in range(12)],
            marker=dict(colors=px.colors.qualitative.Pastel),
            textinfo="none",
        )
    )
    fig.update_layout(
        title="Rides by Hour (problematic pie)",
        showlegend=True,
        legend=dict(font=dict(size=9)),
        height=420,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        autosize=True,
    )
    return fig


def _build_dual_axis_mislead() -> go.Figure:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    openings = [8120, 8180, 8250, 8190, 8210, 8280]
    unrate = [4.2, 4.0, 3.85, 3.7, 3.55, 3.45]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=months, y=openings, name="Openings",
            line=dict(color="#2563eb", width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=months, y=unrate, name="Unemployment",
            yaxis="y2",
            line=dict(color="#dc2626", width=3),
        )
    )
    fig.update_layout(
        title="Openings vs Unemployment (misleading dual axis)",
        yaxis=dict(title="Openings", range=[8100, 8300], gridcolor="#e2e8f0"),
        yaxis2=dict(title="Unemployment", overlaying="y", side="right", range=[3.4, 4.25]),
        xaxis=dict(title="Month"),
        legend=dict(orientation="h", y=1.12),
        **_LAYOUT,
    )
    return fig


def _build_heatmap_rainbow() -> go.Figure:
    remotes = ["On-site", "Hybrid", "Remote"]
    occs = ["Software", "Data", "Product", "Sales", "Support", "Design"]
    z = np.array([
        [12, 45, 88, 22, 15, 30],
        [28, 52, 120, 35, 18, 40],
        [8, 20, 340, 10, 6, 12],
    ])
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=occs,
            y=remotes,
            colorscale="Jet",
            showscale=True,
        )
    )
    fig.update_layout(
        title="Remote × Occupation (rainbow heatmap)",
        xaxis=dict(tickangle=-30),
        height=360,
        margin=dict(l=60, r=20, t=50, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#fafafa",
        autosize=True,
    )
    return fig


def _build_scatter_opaque() -> go.Figure:
    rng = np.random.default_rng(42)
    n = 400
    ages = np.concatenate([rng.normal(32, 6, n // 2), rng.normal(55, 8, n // 2)])
    charges = np.concatenate([
        rng.normal(12000, 3500, n // 2),
        rng.normal(28000, 6000, n // 2),
    ])
    ages = np.clip(ages, 18, 64)
    charges = np.clip(charges, 2000, 55000)
    fig = go.Figure(
        go.Scatter(
            x=ages, y=charges,
            mode="markers",
            marker=dict(size=8, color="#7c3aed", opacity=1.0),
        )
    )
    # Misleading trend across mixed groups
    coef = np.polyfit(ages, charges, 1)
    x_line = np.array([18, 64])
    y_line = coef[0] * x_line + coef[1]
    fig.add_trace(
        go.Scatter(
            x=x_line, y=y_line, mode="lines",
            line=dict(color="#000", width=2, dash="dash"),
            name="Trend",
        )
    )
    fig.update_layout(
        title="Charges vs Age (opaque overplotting)",
        xaxis=dict(title="Age", range=[0, 70], gridcolor="#e2e8f0"),
        yaxis=dict(title="Charges ($)", range=[0, 60000], gridcolor="#e2e8f0"),
        showlegend=False,
        **_LAYOUT,
    )
    return fig


def _build_map_wrong_size() -> go.Figure:
    cities = ["Seattle", "Denver", "Austin", "Chicago", "Boston", "San Francisco"]
    lats = [47.61, 39.74, 30.27, 41.88, 42.36, 37.77]
    lons = [-122.33, -104.99, -97.74, -87.63, -71.06, -122.42]
    counts = [420, 380, 510, 890, 650, 1200]
    fig = go.Figure(
        go.Scattergeo(
            lon=lons,
            lat=lats,
            text=[f"{c}: {n} postings" for c, n in zip(cities, counts)],
            mode="markers",
            marker=dict(size=14, color="#2563eb", opacity=0.7, line=dict(width=1, color="#1e40af")),
        )
    )
    fig.update_geos(
        scope="usa",
        projection=dict(type="albers usa"),
        center=dict(lat=42, lon=-71),
        showland=True,
        landcolor="#f1f5f9",
    )
    fig.update_layout(
        title="Metro Postings (equal bubble sizes)",
        height=400,
        margin=dict(l=0, r=0, t=50, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        autosize=True,
    )
    return fig


_BUILDERS = {
    "truncated_bar": _build_truncated_bar,
    "line_for_categories": _build_line_for_categories,
    "pie_overload": _build_pie_overload,
    "dual_axis_mislead": _build_dual_axis_mislead,
    "heatmap_rainbow": _build_heatmap_rainbow,
    "scatter_opaque": _build_scatter_opaque,
    "map_wrong_size": _build_map_wrong_size,
}


def get_bad_charts_payload() -> dict:
    meta = _load_meta()
    examples = []
    for ex in meta.get("examples", []):
        chart_id = ex["id"]
        builder = _BUILDERS.get(chart_id)
        if not builder:
            continue
        examples.append(
            {
                **ex,
                "figure": _fig_json(builder()),
            }
        )
    return {
        "intro": meta.get("intro", ""),
        "examples": examples,
    }
