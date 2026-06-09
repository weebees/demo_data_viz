"""Anscombe's Quartet and Datasaurus Dozen — visual literacy demos."""
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from config import DEMO_ROOT

ANSCOMBE = {
    "I": {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
          "y": [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]},
    "II": {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
           "y": [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]},
    "III": {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
            "y": [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]},
    "IV": {"x": [8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8],
           "y": [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 5.56, 7.91, 6.89, 6.17]},
}

DATASAURUS_CSV = DEMO_ROOT / "data" / "datasaurus.csv"


def _series_stats(x, y) -> dict:
    xs, ys = pd.Series(x, dtype=float), pd.Series(y, dtype=float)
    corr = xs.corr(ys)
    if pd.isna(corr):
        corr = 0.0
    return {
        "n": len(xs),
        "mean_x": round(float(xs.mean()), 2),
        "mean_y": round(float(ys.mean()), 2),
        "std_x": round(float(xs.std()), 2),
        "std_y": round(float(ys.std()), 2),
        "corr": round(float(corr), 2),
    }


def _load_datasaurus() -> pd.DataFrame:
    return pd.read_csv(DATASAURUS_CSV)


def get_anscombe_payload() -> dict:
    stats_rows = []
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=list(ANSCOMBE.keys()),
        horizontal_spacing=0.08,
        vertical_spacing=0.12,
    )
    positions = [(1, 1), (1, 2), (2, 1), (2, 2)]
    for (label, data), (row, col) in zip(ANSCOMBE.items(), positions):
        st = _series_stats(data["x"], data["y"])
        st["dataset"] = label
        stats_rows.append(st)
        fig.add_trace(
            go.Scatter(
                x=data["x"], y=data["y"],
                mode="markers",
                marker=dict(size=10, color="#f97316", line=dict(width=1, color="#1e293b")),
                name=label,
                showlegend=False,
            ),
            row=row, col=col,
        )
        fig.update_xaxes(range=[0, 20], row=row, col=col)
        fig.update_yaxes(range=[2, 14], row=row, col=col)

    fig.update_layout(
        title="Anscombe's Quartet — identical summaries, different shapes",
        height=520,
        margin=dict(l=40, r=20, t=60, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#fafafa",
        autosize=True,
    )
    return {
        "figure": json.loads(fig.to_json()),
        "stats": stats_rows,
        "message": (
            "All four datasets share nearly the same mean, standard deviation, "
            "and correlation — but the scatter plots tell very different stories."
        ),
    }


def get_datasaurus_payload(dataset: str | None = None) -> dict:
    df = _load_datasaurus()
    datasets = sorted(df["dataset"].unique())
    stats_rows = []
    for name in datasets:
        part = df[df["dataset"] == name]
        st = _series_stats(part["x"], part["y"])
        st["dataset"] = name
        stats_rows.append(st)

    if dataset and dataset in datasets:
        fig = _single_datasaurus_figure(df, dataset)
        return {
            "figure": json.loads(fig.to_json()),
            "stats": stats_rows,
            "datasets": datasets,
            "selected": dataset,
            "message": _datasaurus_message(),
        }

    fig = _datasaurus_grid_figure(df, datasets)
    return {
        "figure": json.loads(fig.to_json()),
        "stats": stats_rows,
        "datasets": datasets,
        "selected": dataset or "dino",
        "message": _datasaurus_message(),
    }


def _datasaurus_message() -> str:
    return (
        "Each dataset in the Datasaurus Dozen has the same mean, standard deviation, "
        "and correlation — yet the point clouds form a dinosaur, a star, a circle, and more. "
        "Summary tables alone can deceive."
    )


def _single_datasaurus_figure(df: pd.DataFrame, dataset: str) -> go.Figure:
    part = df[df["dataset"] == dataset]
    fig = go.Figure(
        go.Scatter(
            x=part["x"], y=part["y"],
            mode="markers",
            marker=dict(size=7, color="#059669", line=dict(width=0.5, color="#064e3b")),
        )
    )
    fig.update_layout(
        title=f"Datasaurus Dozen — {dataset}",
        height=420,
        margin=dict(l=50, r=20, t=50, b=50),
        xaxis_title="x",
        yaxis_title="y",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#fafafa",
        autosize=True,
    )
    return fig


def _datasaurus_grid_figure(df: pd.DataFrame, datasets: list) -> go.Figure:
    cols = 3
    rows = (len(datasets) + cols - 1) // cols
    fig = make_subplots(
        rows=rows, cols=cols,
        subplot_titles=datasets,
        horizontal_spacing=0.06,
        vertical_spacing=0.08,
    )
    for i, name in enumerate(datasets):
        r, c = i // cols + 1, i % cols + 1
        part = df[df["dataset"] == name]
        fig.add_trace(
            go.Scatter(
                x=part["x"], y=part["y"],
                mode="markers",
                marker=dict(size=4, color="#2563eb"),
                showlegend=False,
            ),
            row=r, col=c,
        )
        fig.update_xaxes(showticklabels=False, row=r, col=c)
        fig.update_yaxes(showticklabels=False, row=r, col=c)

    fig.update_layout(
        title="Datasaurus Dozen — same statistics, different pictures (13 datasets)",
        height=max(720, rows * 180),
        margin=dict(l=30, r=20, t=70, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        autosize=True,
    )
    return fig
