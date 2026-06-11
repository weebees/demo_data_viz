"""Big data visualization pitfalls - teaching demos."""
import json
from pathlib import Path

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import yaml

from config import CONTENT_DIR

BIG_DATA_VIZ_PATH = CONTENT_DIR / "big_data_viz.yaml"
SNIPPETS_DIR = CONTENT_DIR / "big_data_viz" / "snippets"

_LAYOUT = dict(
    margin=dict(l=48, r=16, t=48, b=40),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="#fafafa",
    height=300,
    autosize=True,
)


def _load_yaml() -> dict:
    with open(BIG_DATA_VIZ_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _load_snippet(pitfall_id: str, variant: str) -> str:
    path = SNIPPETS_DIR / f"{pitfall_id}_{variant}.py"
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8").strip()


def load_big_data_viz_page() -> dict:
    data = _load_yaml()
    pitfalls = []
    for raw in data.get("pitfalls") or []:
        p = dict(raw)
        pid = p.get("id", "")
        p["code_before"] = _load_snippet(pid, "before")
        p["code_after"] = _load_snippet(pid, "after")
        pitfalls.append(p)
    return {
        "intro": (data.get("intro") or "").strip(),
        "pitfalls": pitfalls,
        "pitfall_count": len(pitfalls),
    }


def _json(fig: go.Figure) -> dict:
    return json.loads(fig.to_json())


def _two_cluster_df(n: int = 4000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    half = n // 2
    return pd.DataFrame({
        "x": np.concatenate([rng.normal(2, 1, half), rng.normal(-2, 1, half)]),
        "y": np.concatenate([rng.normal(2, 1, half), rng.normal(-2, 1, half)]),
        "group": ["A"] * half + ["B"] * half,
    })


def _gaussian_cloud(n: int = 8000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame({"x": rng.normal(0, 1, n), "y": rng.normal(0, 1, n)})


def _rare_tail_df(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    main = pd.DataFrame({"x": rng.normal(0, 1, 9500), "y": rng.normal(0, 1, 9500)})
    rare = pd.DataFrame({"x": rng.normal(6, 0.4, 50), "y": rng.normal(6, 0.4, 50)})
    return pd.concat([main, rare], ignore_index=True)


def _overplotting_before() -> go.Figure:
    df = _two_cluster_df()
    fig = px.scatter(df, x="x", y="y", color="group", opacity=1.0)
    fig.update_traces(marker=dict(size=5))
    fig.update_layout(title="Opaque scatter: overlap hides density", **_LAYOUT)
    return fig


def _overplotting_after() -> go.Figure:
    df = _two_cluster_df()
    fig = px.scatter(df, x="x", y="y", color="group", opacity=0.15)
    fig.update_traces(marker=dict(size=5))
    fig.update_layout(title="Alpha scatter: density visible", **_LAYOUT)
    return fig


def _oversaturation_before() -> go.Figure:
    df = _gaussian_cloud()
    fig = px.scatter(df, x="x", y="y", opacity=0.25, color_discrete_sequence=["#2563eb"])
    fig.update_traces(marker=dict(size=4))
    fig.update_layout(title="Semi-transparent: core saturates", showlegend=False, **_LAYOUT)
    return fig


def _oversaturation_after() -> go.Figure:
    df = _gaussian_cloud()
    fig = px.density_heatmap(df, x="x", y="y", nbinsx=35, nbinsy=35, color_continuous_scale="Blues")
    fig.update_layout(title="2D binning: count maps to color", **_LAYOUT)
    return fig


def _undersampling_before() -> go.Figure:
    df = _rare_tail_df()
    sample = df.sample(n=100, random_state=7)
    fig = px.scatter(sample, x="x", y="y", color_discrete_sequence=["#2563eb"])
    fig.update_traces(marker=dict(size=8))
    fig.update_layout(title="Random n=100: rare cluster missing", showlegend=False, **_LAYOUT)
    return fig


def _undersampling_after() -> go.Figure:
    df = _rare_tail_df()
    fig = px.density_heatmap(df, x="x", y="y", nbinsx=40, nbinsy=40, color_continuous_scale="Blues")
    fig.update_layout(title="Full data binned: tail preserved", **_LAYOUT)
    return fig


def _undersaturation_before() -> go.Figure:
    rng = np.random.default_rng(42)
    df = pd.DataFrame({"x": rng.normal(0, 1.5, 3000), "y": rng.normal(0, 1.5, 3000)})
    fig = px.scatter(df, x="x", y="y", opacity=0.02, color_discrete_sequence=["#2563eb"])
    fig.update_traces(marker=dict(size=6))
    fig.update_layout(title="Alpha too low: no visible structure", showlegend=False, **_LAYOUT)
    return fig


def _undersaturation_after() -> go.Figure:
    rng = np.random.default_rng(42)
    df = pd.DataFrame({"x": rng.normal(0, 1.5, 3000), "y": rng.normal(0, 1.5, 3000)})
    fig = px.scatter(df, x="x", y="y", opacity=0.35, color_discrete_sequence=["#2563eb"])
    fig.update_traces(marker=dict(size=6))
    fig.update_layout(title="Tuned alpha: clusters readable", showlegend=False, **_LAYOUT)
    return fig


def _underutilized_range_before() -> go.Figure:
    rng = np.random.default_rng(42)
    months = list(range(1, 13))
    values = (100 + rng.normal(0, 0.4, 12)).tolist()
    fig = go.Figure(go.Scatter(x=months, y=values, mode="lines+markers", line_color="#2563eb"))
    fig.update_layout(
        title="Y-axis 0-120: variation looks flat",
        xaxis_title="Month",
        yaxis_title="Index",
        yaxis=dict(range=[0, 120]),
        **_LAYOUT,
    )
    return fig


def _underutilized_range_after() -> go.Figure:
    rng = np.random.default_rng(42)
    months = list(range(1, 13))
    values = (100 + rng.normal(0, 0.4, 12)).tolist()
    fig = go.Figure(go.Scatter(x=months, y=values, mode="lines+markers", line_color="#2563eb"))
    fig.update_layout(
        title="Zoomed axis: variation visible",
        xaxis_title="Month",
        yaxis_title="Index",
        yaxis=dict(range=[98.5, 101.5]),
        **_LAYOUT,
    )
    return fig


def _nonuniform_colormap_before() -> go.Figure:
    df = _gaussian_cloud(n=6000)
    fig = px.density_heatmap(df, x="x", y="y", nbinsx=30, nbinsy=30, color_continuous_scale="Jet")
    fig.update_layout(title="Jet: perceptual banding", **_LAYOUT)
    return fig


def _nonuniform_colormap_after() -> go.Figure:
    df = _gaussian_cloud(n=6000)
    fig = px.density_heatmap(df, x="x", y="y", nbinsx=30, nbinsy=30, color_continuous_scale="Viridis")
    fig.update_layout(title="Viridis: uniform perceived steps", **_LAYOUT)
    return fig


_BUILDERS: dict[str, tuple] = {
    "overplotting": (_overplotting_before, _overplotting_after),
    "oversaturation": (_oversaturation_before, _oversaturation_after),
    "undersampling": (_undersampling_before, _undersampling_after),
    "undersaturation": (_undersaturation_before, _undersaturation_after),
    "underutilized_range": (_underutilized_range_before, _underutilized_range_after),
    "nonuniform_colormap": (_nonuniform_colormap_before, _nonuniform_colormap_after),
}


def get_pitfall_demos(pitfall_id: str) -> dict:
    builders = _BUILDERS.get(pitfall_id)
    if not builders:
        return {"before": None, "after": None}
    before_fn, after_fn = builders
    return {"before": _json(before_fn()), "after": _json(after_fn())}
