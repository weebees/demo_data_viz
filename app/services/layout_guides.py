"""Layout guides teaching page - visual hierarchy principles and Plotly demos."""
import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import yaml
from plotly.subplots import make_subplots

from config import CONTENT_DIR

LAYOUT_GUIDES_PATH = CONTENT_DIR / "layout_guides.yaml"
SNIPPETS_DIR = CONTENT_DIR / "layout_guides" / "snippets"

_DEPTS = ["Eng", "Sales", "Finance", "HR"]
_SALARIES = [142, 98, 112, 87]
_QUARTERS = ["Q1", "Q2", "Q3", "Q4"]
_SIGNUPS = [40, 52, 78, 61]
_TREND_X = [1, 2, 3, 4]
_TREND_Y = [12, 15, 11, 18]

_LAYOUT = dict(
    margin=dict(l=48, r=16, t=48, b=40),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#fafafa",
    height=280,
    autosize=True,
    showlegend=False,
)


def _load_yaml() -> dict:
    with open(LAYOUT_GUIDES_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _load_snippet(principle_id: str, variant: str) -> str:
    path = SNIPPETS_DIR / f"{principle_id}_{variant}.py"
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()


def load_layout_guides_page() -> dict:
    data = _load_yaml()
    principles = []
    for raw in data.get("principles") or []:
        principle = dict(raw)
        pid = principle.get("id", "")
        principle["code_before"] = _load_snippet(pid, "before")
        principle["code_after"] = _load_snippet(pid, "after")
        principles.append(principle)
    return {
        "intro": (data.get("intro") or "").strip(),
        "principles": principles,
        "principle_count": len(principles),
    }


def _json(fig: go.Figure) -> dict:
    return json.loads(fig.to_json())


def _alignment_before() -> go.Figure:
    fig = make_subplots(rows=2, cols=1, subplot_titles=("Revenue", "Churn %"))
    fig.add_trace(go.Bar(x=["Q1", "Q2", "Q3"], y=[42, 55, 48], marker_color="#3b82f6"), row=1, col=1)
    fig.add_trace(go.Bar(x=["Q1", "Q2", "Q3"], y=[2.1, 1.9, 2.4], marker_color="#ef4444"), row=2, col=1)
    fig.update_xaxes(domain=[0.18, 0.95], row=1, col=1)
    fig.update_xaxes(domain=[0.02, 0.78], row=2, col=1)
    fig.update_annotations(selector=dict(text="Churn %"), x=0.5, xanchor="center")
    fig.update_annotations(selector=dict(text="Revenue"), x=0.12, xanchor="left")
    fig.update_layout(title="Misaligned panels", **_LAYOUT)
    return fig


def _alignment_after() -> go.Figure:
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.12,
                        subplot_titles=("Revenue", "Churn %"))
    fig.add_trace(go.Bar(x=["Q1", "Q2", "Q3"], y=[42, 55, 48], marker_color="#3b82f6"), row=1, col=1)
    fig.add_trace(go.Bar(x=["Q1", "Q2", "Q3"], y=[2.1, 1.9, 2.4], marker_color="#ef4444"), row=2, col=1)
    fig.update_yaxes(title_text="M USD", row=1, col=1)
    fig.update_yaxes(title_text="%", row=2, col=1)
    for ann in fig.layout.annotations:
        ann.update(x=0, xanchor="left")
    fig.update_layout(title="Aligned shared margins", **_LAYOUT)
    return fig


def _repetition_before() -> go.Figure:
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Sales", "Operations"))
    fig.add_trace(go.Bar(x=["A", "B"], y=[12, 19], marker_color="#e6194b",
                         text=[12, 19], textposition="outside"), row=1, col=1)
    fig.add_trace(go.Bar(x=["A", "B"], y=[8, 14], marker_color="#3cb44b",
                         text=[8, 14], textposition="outside"), row=1, col=2)
    fig.update_layout(
        title="Mixed colors and fonts",
        font=dict(family="Georgia", size=13),
        **_LAYOUT,
    )
    return fig


def _repetition_after() -> go.Figure:
    fig = make_subplots(rows=1, cols=2, subplot_titles=("Sales", "Operations"))
    fig.add_trace(go.Bar(x=["A", "B"], y=[12, 19], marker_color="#2563eb",
                         text=[12, 19], textposition="outside"), row=1, col=1)
    fig.add_trace(go.Bar(x=["A", "B"], y=[8, 14], marker_color="#2563eb",
                         text=[8, 14], textposition="outside"), row=1, col=2)
    fig.update_layout(
        title="Shared theme",
        font=dict(family="Segoe UI, sans-serif", size=12, color="#334155"),
        **_LAYOUT,
    )
    fig.update_xaxes(showgrid=False, linecolor="#94a3b8")
    fig.update_yaxes(gridcolor="#e2e8f0", linecolor="#94a3b8")
    return fig


def _leading_lines_before() -> go.Figure:
    fig = go.Figure(go.Bar(x=_QUARTERS, y=_SIGNUPS, marker_color="#94a3b8"))
    fig.add_annotation(
        x=0.82, y=0.92, xref="paper", yref="paper",
        text="Peak in Q3", showarrow=False,
        font=dict(size=11, color="#64748b"),
    )
    fig.update_layout(title="Floating label (no pointer)", yaxis_title="Sign-ups", **_LAYOUT)
    return fig


def _leading_lines_after() -> go.Figure:
    colors = ["#94a3b8" if q != "Q3" else "#2563eb" for q in _QUARTERS]
    fig = go.Figure(go.Bar(x=_QUARTERS, y=_SIGNUPS, marker_color=colors))
    fig.add_annotation(
        x="Q3", y=78, ax=0.5, ay=-55,
        text="Peak in Q3", showarrow=True,
        arrowhead=2, arrowcolor="#2563eb", arrowwidth=1.5,
        font=dict(size=11, color="#2563eb"),
    )
    fig.update_layout(title="Arrow guides the eye", yaxis_title="Sign-ups", **_LAYOUT)
    return fig


def _rule_of_thirds_before() -> go.Figure:
    fig = go.Figure(go.Scatter(x=_TREND_X, y=_TREND_Y, mode="lines+markers", line_color="#2563eb"))
    fig.update_layout(
        title=dict(text="Revenue trend", x=0.5, xanchor="center"),
        xaxis_title="Quarter",
        yaxis_title="M USD",
        **_LAYOUT,
    )
    fig.add_annotation(
        x=0.5, y=0.5, xref="paper", yref="paper",
        text="$4.2M", showarrow=False,
        font=dict(size=26, color="#0f172a"),
    )
    return fig


def _rule_of_thirds_after() -> go.Figure:
    fig = go.Figure(go.Scatter(x=_TREND_X, y=_TREND_Y, mode="lines+markers", line_color="#2563eb"))
    shapes = []
    for frac in (1 / 3, 2 / 3):
        shapes.append(dict(type="line", xref="paper", yref="paper",
                           x0=frac, x1=frac, y0=0, y1=1,
                           line=dict(color="rgba(37,99,235,0.35)", width=1, dash="dash")))
        shapes.append(dict(type="line", xref="paper", yref="paper",
                           x0=0, x1=1, y0=frac, y1=frac,
                           line=dict(color="rgba(37,99,235,0.35)", width=1, dash="dash")))
    fig.update_layout(
        title=dict(text="Revenue trend", x=0, xanchor="left"),
        xaxis_title="Quarter",
        yaxis_title="M USD",
        shapes=shapes,
        **_LAYOUT,
    )
    fig.add_annotation(
        x=0.06, y=0.88, xref="paper", yref="paper",
        text="$4.2M", showarrow=False,
        font=dict(size=22, color="#0f172a"),
    )
    fig.add_annotation(
        x=0.06, y=0.78, xref="paper", yref="paper",
        text="YTD revenue", showarrow=False,
        font=dict(size=10, color="#64748b"),
    )
    return fig


def _perspective_before() -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=_TREND_X, y=_TREND_Y, mode="lines+markers",
        line=dict(color="#0f172a", width=2),
        marker=dict(size=8, color="#0f172a"),
    ))
    fig.update_layout(
        title="Active users",
        xaxis=dict(showgrid=True, gridcolor="#0f172a", gridwidth=1),
        yaxis=dict(showgrid=True, gridcolor="#0f172a", gridwidth=1),
        **_LAYOUT,
    )
    return fig


def _perspective_after() -> go.Figure:
    fig = go.Figure(go.Scatter(
        x=_TREND_X, y=_TREND_Y, mode="lines+markers",
        line=dict(color="#2563eb", width=2.5),
        marker=dict(size=9, color="#2563eb"),
    ))
    fig.update_layout(
        title="Active users",
        xaxis=dict(showgrid=True, gridcolor="#cbd5e1", gridwidth=0.5),
        yaxis=dict(showgrid=True, gridcolor="#cbd5e1", gridwidth=0.5),
        **_LAYOUT,
    )
    return fig


def _size_scale_before() -> go.Figure:
    fig = go.Figure()
    for i, (val, lbl) in enumerate([("$4.2M", "Revenue"), ("2.1%", "Churn"), ("94", "NPS")]):
        x = 0.17 + i * 0.33
        fig.add_annotation(x=x, y=0.58, xref="paper", yref="paper", text=val,
                         font=dict(size=18, color="#0f172a"), showarrow=False)
        fig.add_annotation(x=x, y=0.32, xref="paper", yref="paper", text=lbl,
                         font=dict(size=18, color="#0f172a"), showarrow=False)
    fig.update_layout(
        title="Equal visual weight",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        height=220, margin=dict(l=20, r=20, t=44, b=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#fafafa",
    )
    return fig


def _size_scale_after() -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(x=0.22, y=0.58, xref="paper", yref="paper", text="$4.2M",
                       font=dict(size=28, color="#2563eb"), showarrow=False)
    fig.add_annotation(x=0.22, y=0.28, xref="paper", yref="paper", text="Revenue (primary)",
                       font=dict(size=11, color="#64748b"), showarrow=False)
    for x, val, lbl in [(0.62, "2.1%", "Churn"), (0.84, "94", "NPS")]:
        fig.add_annotation(x=x, y=0.55, xref="paper", yref="paper", text=val,
                           font=dict(size=16, color="#0f172a"), showarrow=False)
        fig.add_annotation(x=x, y=0.28, xref="paper", yref="paper", text=lbl,
                           font=dict(size=10, color="#64748b"), showarrow=False)
    fig.update_layout(
        title=dict(text="Executive summary", x=0.02, xanchor="left", font=dict(size=13)),
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        height=220, margin=dict(l=20, r=20, t=44, b=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#fafafa",
    )
    return fig


def _color_contrast_before() -> go.Figure:
    return _hierarchy_scatter(light_grid=False)


def _color_contrast_after() -> go.Figure:
    return _hierarchy_scatter(light_grid=True)


def _hierarchy_scatter(*, light_grid: bool) -> go.Figure:
    rng = np.random.default_rng(0)
    x = np.sort(rng.random(50) * 40)
    y = 0.5 * x**2 - 8 * x + rng.normal(0, 50, 50)
    coeffs = np.polyfit(x, y, 2)
    x_line = np.linspace(x.min(), x.max(), 100)
    y_line = np.polyval(coeffs, x_line)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=y, mode="markers", marker=dict(color="#0f172a", size=6)))
    fig.add_trace(go.Scatter(x=x_line, y=y_line, mode="lines", line=dict(color="#0f172a", width=2)))

    grid_color = "#cbd5e1" if light_grid else "#0f172a"
    grid_width = 0.5 if light_grid else 1.0
    title = "Muted grid" if light_grid else "Heavy grid competes with data"

    fig.update_layout(
        title=title,
        xaxis=dict(showgrid=True, gridcolor=grid_color, gridwidth=grid_width, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor=grid_color, gridwidth=grid_width, zeroline=False),
        **_LAYOUT,
    )
    return fig


def _typography_before() -> go.Figure:
    df = px.data.gapminder().query("year == 2007 & continent == 'Europe'").head(6)
    fig = px.bar(df, x="country", y="gdpPercap", title="GDP per capita")
    fig.update_layout(font=dict(size=14), xaxis_title="country", yaxis_title="gdpPercap", **_LAYOUT)
    return fig


def _typography_after() -> go.Figure:
    df = px.data.gapminder().query("year == 2007 & continent == 'Europe'").head(6)
    fig = px.bar(df, x="country", y="gdpPercap", title="GDP per capita (Europe, 2007)")
    fig.update_layout(
        title=dict(font=dict(size=16, color="#0f172a")),
        font=dict(family="Segoe UI, sans-serif", size=11, color="#334155"),
        xaxis=dict(title=dict(text="Country", font=dict(size=12, color="#64748b")),
                   tickfont=dict(size=10)),
        yaxis=dict(title=dict(text="GDP per capita (USD)", font=dict(size=12, color="#64748b")),
                   tickfont=dict(size=10)),
        **_LAYOUT,
    )
    return fig


def _spacing_before() -> go.Figure:
    fig = make_subplots(rows=2, cols=2, subplot_titles=["Metric"] * 4, vertical_spacing=0.06, horizontal_spacing=0.06)
    for r in (1, 2):
        for c in (1, 2):
            fig.add_trace(
                go.Scatter(x=[1, 2, 3], y=[2, 4, 3], mode="lines+markers", line_color="#2563eb",
                           showlegend=False),
                row=r, col=c,
            )
    fig.update_layout(title="Cramped dashboard", height=300, margin=dict(l=40, r=16, t=50, b=36),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#fafafa")
    return fig


def _spacing_after() -> go.Figure:
    fig = make_subplots(rows=2, cols=2, subplot_titles=["Metric"] * 4, vertical_spacing=0.18, horizontal_spacing=0.12)
    for r in (1, 2):
        for c in (1, 2):
            fig.add_trace(
                go.Scatter(x=[1, 2, 3], y=[2, 4, 3], mode="lines+markers", line_color="#2563eb",
                           showlegend=False),
                row=r, col=c,
            )
    fig.update_layout(title="Breathing room between panels", height=300, margin=dict(l=48, r=16, t=50, b=40),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#fafafa")
    return fig


def _proximity_before() -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=_DEPTS, y=_SALARIES, marker_color="#94a3b8", showlegend=False))
    fig.add_trace(go.Scatter(
        x=[None], y=[None], mode="markers", name="Engineering",
        marker=dict(size=10, color="#94a3b8"),
    ))
    fig.add_annotation(
        x=0.04, y=0.96, xref="paper", yref="paper", text="$142K",
        font=dict(size=18, color="#0f172a"), showarrow=False,
    )
    fig.update_layout(
        title="KPI and legend far from the bars",
        yaxis_title="Salary ($K)",
        legend=dict(y=-0.32, x=0.92, xanchor="right"),
        margin=dict(l=48, r=16, t=48, b=64),
        height=300,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#fafafa",
        autosize=True,
    )
    return fig


def _proximity_after() -> go.Figure:
    colors = ["#2563eb" if d == "Eng" else "#94a3b8" for d in _DEPTS]
    fig = go.Figure(go.Bar(
        x=_DEPTS, y=_SALARIES, marker_color=colors,
        text=[f"${v}K" for v in _SALARIES], textposition="outside",
        textfont=dict(size=11, color="#0f172a"),
    ))
    fig.update_layout(title="Direct labels on bars", yaxis_title="Salary ($K)", **_LAYOUT)
    return fig


_DEMO_BUILDERS: dict[str, tuple] = {
    "alignment": (_alignment_before, _alignment_after),
    "repetition": (_repetition_before, _repetition_after),
    "leading_lines": (_leading_lines_before, _leading_lines_after),
    "rule_of_thirds": (_rule_of_thirds_before, _rule_of_thirds_after),
    "perspective": (_perspective_before, _perspective_after),
    "size_scale": (_size_scale_before, _size_scale_after),
    "color_contrast": (_color_contrast_before, _color_contrast_after),
    "typography": (_typography_before, _typography_after),
    "spacing": (_spacing_before, _spacing_after),
    "proximity": (_proximity_before, _proximity_after),
}


def get_principle_demos(principle_id: str) -> dict:
    builders = _DEMO_BUILDERS.get(principle_id)
    if not builders:
        return {"before": None, "after": None}
    before_fn, after_fn = builders
    return {"before": _json(before_fn()), "after": _json(after_fn())}


def get_color_contrast_demo() -> dict:
    demos = get_principle_demos("color_contrast")
    return {"heavy": demos["before"], "light": demos["after"]}
