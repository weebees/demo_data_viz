"""Syntax guide - compare Matplotlib, Seaborn, Plotly, and ggplot (plotnine)."""
import base64
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import seaborn as sns  # noqa: E402
import yaml  # noqa: E402

from config import CONTENT_DIR

SYNTAX_GUIDE_PATH = CONTENT_DIR / "syntax_guide.yaml"

_PRIMARY = "#2563eb"
_MUTED = "#94a3b8"
_BG = "#fafafa"
_GRID = "#e2e8f0"

_LAYOUT = dict(
    margin=dict(l=44, r=12, t=40, b=36),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor=_BG,
    height=240,
    autosize=True,
    font=dict(family="Segoe UI, sans-serif", size=11, color="#334155"),
)


def _load_yaml() -> dict:
    with open(SYNTAX_GUIDE_PATH, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _dept_df() -> pd.DataFrame:
    return pd.DataFrame({
        "dept": ["Eng", "Sales", "Finance", "HR"],
        "count": [128, 94, 112, 87],
    })


def _month_df() -> pd.DataFrame:
    return pd.DataFrame({
        "month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "signups": [40, 52, 48, 61, 55, 70],
    })


def _multi_dept_df() -> pd.DataFrame:
    rows = []
    eng = [40, 52, 48, 61, 55, 70]
    sales = [28, 31, 29, 35, 33, 38]
    for i, month in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun"]):
        rows.append({"month": month, "signups": eng[i], "dept": "Eng"})
        rows.append({"month": month, "signups": sales[i], "dept": "Sales"})
    return pd.DataFrame(rows)


def _scatter_df() -> pd.DataFrame:
    return pd.DataFrame({
        "exp": [10, 22, 18, 35, 28],
        "salary": [88, 112, 95, 142, 118],
    })


def _fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("ascii")


def _style_ax(ax, *, title: str | None = None) -> None:
    ax.set_facecolor(_BG)
    ax.grid(True, linestyle="-.", linewidth=0.5, color=_GRID)
    for spine in ax.spines.values():
        spine.set_color(_GRID)
    if title:
        ax.set_title(title, fontsize=11, fontweight="600", loc="left", pad=8)


def _render_matplotlib(chart: str) -> str:
    fig, ax = plt.subplots(figsize=(4.2, 2.8), facecolor="white")

    if chart == "figure_axes":
        ax.plot([1, 2, 3], [2, 4, 3], marker="o", color=_PRIMARY)
        ax.set_xlim(0.5, 3.5)
        ax.set_ylim(1, 5)
        _style_ax(ax, title="Figure + axes")

    elif chart == "bar":
        df = _dept_df()
        ax.bar(df["dept"], df["count"], color=_PRIMARY)
        ax.set_ylabel("Postings")
        _style_ax(ax, title="Job postings by department")
        ax.annotate(
            "Peak hiring", xy=(0, 128), xytext=(1.2, 138),
            arrowprops=dict(arrowstyle="->", color=_PRIMARY), fontsize=8,
        )

    elif chart == "line":
        df = _month_df()
        ax.plot(df["month"], df["signups"], marker="o", color=_PRIMARY)
        ax.set_ylabel("Sign-ups")
        _style_ax(ax, title="Monthly sign-ups")

    elif chart == "scatter":
        df = _scatter_df()
        ax.scatter(df["exp"], df["salary"], color=_PRIMARY, s=50)
        ax.set_xlabel("Years experience")
        ax.set_ylabel("Salary ($K)")
        _style_ax(ax, title="Salary vs experience")

    elif chart == "color_bar":
        df = _dept_df()
        colors = [_PRIMARY if d == "Eng" else _MUTED for d in df["dept"]]
        ax.bar(df["dept"], df["count"], color=colors)
        ax.set_ylabel("Postings")
        _style_ax(ax, title="Highlight one department")

    elif chart == "color_line":
        df = _multi_dept_df()
        for dept, color in [("Eng", _PRIMARY), ("Sales", _MUTED)]:
            sub = df[df["dept"] == dept]
            ax.plot(sub["month"], sub["signups"], marker="o", label=dept, color=color)
        ax.legend(loc="upper left", frameon=False, fontsize=8)
        ax.set_ylabel("Sign-ups")
        _style_ax(ax, title="Sign-ups by department")

    elif chart == "facet":
        plt.close(fig)
        df = _multi_dept_df()
        fig, axes = plt.subplots(1, 2, figsize=(4.2, 2.8), sharey=True, facecolor="white")
        for sub_ax, dept in zip(axes, ["Eng", "Sales"]):
            sub = df[df["dept"] == dept]
            sub_ax.plot(sub["month"], sub["signups"], marker="o", color=_PRIMARY)
            sub_ax.set_title(dept, fontsize=10, loc="left")
            _style_ax(sub_ax)
        fig.suptitle("Faceted line charts", fontsize=11, fontweight="600", x=0.02, ha="left")
        return _fig_to_b64(fig)

    return _fig_to_b64(fig)


def _render_seaborn(chart: str) -> str:
    sns.set_theme(style="whitegrid", font_scale=0.9)
    fig, ax = plt.subplots(figsize=(4.2, 2.8), facecolor="white")

    if chart == "figure_axes":
        sns.lineplot(x=[1, 2, 3], y=[2, 4, 3], marker="o", color=_PRIMARY, ax=ax)
        _style_ax(ax, title="Seaborn on matplotlib axes")

    elif chart == "bar":
        sns.barplot(data=_dept_df(), x="dept", y="count", color=_PRIMARY, ax=ax)
        ax.set_ylabel("Postings")
        _style_ax(ax, title="Job postings by department")

    elif chart == "line":
        sns.lineplot(data=_month_df(), x="month", y="signups", marker="o", color=_PRIMARY, ax=ax)
        ax.set_ylabel("Sign-ups")
        _style_ax(ax, title="Monthly sign-ups")

    elif chart == "scatter":
        sns.scatterplot(data=_scatter_df(), x="exp", y="salary", color=_PRIMARY, s=55, ax=ax)
        ax.set_xlabel("Years experience")
        ax.set_ylabel("Salary ($K)")
        _style_ax(ax, title="Salary vs experience")

    elif chart == "color_bar":
        df = _dept_df()
        palette = [_PRIMARY if d == "Eng" else _MUTED for d in df["dept"]]
        sns.barplot(data=df, x="dept", y="count", hue="dept", palette=palette, legend=False, ax=ax)
        ax.set_ylabel("Postings")
        _style_ax(ax, title="Highlight one department")

    elif chart == "color_line":
        sns.lineplot(data=_multi_dept_df(), x="month", y="signups", hue="dept", marker="o", ax=ax)
        ax.legend(title="Department", loc="upper left", frameon=False, fontsize=8)
        ax.set_ylabel("Sign-ups")
        _style_ax(ax, title="Sign-ups by department")

    elif chart == "facet":
        plt.close(fig)
        g = sns.FacetGrid(_multi_dept_df(), col="dept", sharey=True, height=2.4, aspect=1.1)
        g.map_dataframe(sns.lineplot, x="month", y="signups", marker="o", color=_PRIMARY)
        g.set_axis_labels("", "Sign-ups")
        g.fig.suptitle("Faceted line charts", fontsize=11, fontweight="600", x=0.02, ha="left")
        g.fig.set_facecolor("white")
        return _fig_to_b64(g.fig)

    return _fig_to_b64(fig)


def _render_plotly(chart: str) -> dict:
    if chart == "figure_axes":
        fig = go.Figure(go.Scatter(x=[1, 2, 3], y=[2, 4, 3], mode="lines+markers", line_color=_PRIMARY))
        fig.update_layout(title="Figure + traces", **_LAYOUT)

    elif chart == "bar":
        df = _dept_df()
        fig = px.bar(df, x="dept", y="count", color_discrete_sequence=[_PRIMARY])
        fig.add_annotation(x="Eng", y=128, text="Peak hiring", showarrow=True, arrowhead=2, ay=-35,
                           font=dict(size=10, color=_PRIMARY))
        fig.update_layout(title="Job postings by department", yaxis_title="Postings", showlegend=False, **_LAYOUT)

    elif chart == "line":
        df = _month_df()
        fig = px.line(df, x="month", y="signups", markers=True, color_discrete_sequence=[_PRIMARY])
        fig.update_layout(title="Monthly sign-ups", yaxis_title="Sign-ups", showlegend=False, **_LAYOUT)

    elif chart == "scatter":
        df = _scatter_df()
        fig = px.scatter(df, x="exp", y="salary", color_discrete_sequence=[_PRIMARY])
        fig.update_layout(
            title="Salary vs experience",
            xaxis_title="Years experience",
            yaxis_title="Salary ($K)",
            showlegend=False,
            **_LAYOUT,
        )

    elif chart == "color_bar":
        df = _dept_df()
        colors = [_PRIMARY if d == "Eng" else _MUTED for d in df["dept"]]
        fig = go.Figure(go.Bar(x=df["dept"], y=df["count"], marker_color=colors))
        fig.update_layout(title="Highlight one department", yaxis_title="Postings", **_LAYOUT)

    elif chart == "color_line":
        df = _multi_dept_df()
        fig = px.line(df, x="month", y="signups", color="dept", markers=True,
                      color_discrete_map={"Eng": _PRIMARY, "Sales": _MUTED})
        fig.update_layout(
            title="Sign-ups by department",
            yaxis_title="Sign-ups",
            legend=dict(title="Department", orientation="h", y=1.12, x=0),
            **_LAYOUT,
        )

    elif chart == "facet":
        df = _multi_dept_df()
        fig = px.line(df, x="month", y="signups", color="dept", facet_col="dept", markers=True,
                      color_discrete_map={"Eng": _PRIMARY, "Sales": _MUTED})
        fig.update_layout(title="Faceted line charts", showlegend=False, height=260, margin=_LAYOUT["margin"])

    else:
        fig = go.Figure()

    fig.update_layout(
        plot_bgcolor=_BG,
        xaxis=dict(showgrid=True, gridcolor=_GRID),
        yaxis=dict(showgrid=True, gridcolor=_GRID),
    )
    return json.loads(fig.to_json())


def _render_ggplot(chart: str) -> str:
    try:
        from plotnine import (
            ggplot,
            aes,
            geom_line,
            geom_point,
            geom_col,
            facet_wrap,
            labs,
            theme,
            theme_minimal,
            element_line,
            element_rect,
            element_text,
            annotate,
            scale_fill_manual,
            scale_color_manual,
        )
    except ImportError:
        fig, ax = plt.subplots(figsize=(4.2, 2.8), facecolor="white")
        ax.text(0.5, 0.5, "Install plotnine:\npip install plotnine", ha="center", va="center", fontsize=10)
        ax.axis("off")
        return _fig_to_b64(fig)

    base_theme = (
        theme_minimal()
        + theme(
            figure_size=(4.2, 2.8),
            panel_grid_major=element_line(color=_GRID),
            panel_background=element_rect(fill=_BG),
            plot_title=element_text(size=11, weight="bold", ha="left"),
        )
    )

    if chart == "figure_axes":
        df = pd.DataFrame({"x": [1, 2, 3], "y": [2, 4, 3]})
        p = ggplot(df, aes(x="x", y="y")) + geom_line(color=_PRIMARY) + geom_point(color=_PRIMARY)
        p = p + labs(title="ggplot layers") + base_theme

    elif chart == "bar":
        df = _dept_df()
        p = (
            ggplot(df, aes(x="dept", y="count"))
            + geom_col(fill=_PRIMARY)
            + labs(title="Job postings by department", y="Postings")
            + annotate("text", x="Eng", y=128, label="Peak hiring", ha="left", size=8, color=_PRIMARY)
            + base_theme
        )

    elif chart == "line":
        df = _month_df()
        p = (
            ggplot(df, aes(x="month", y="signups", group=1))
            + geom_line(color=_PRIMARY)
            + geom_point(color=_PRIMARY)
            + labs(title="Monthly sign-ups", y="Sign-ups")
            + base_theme
        )

    elif chart == "scatter":
        df = _scatter_df()
        p = (
            ggplot(df, aes(x="exp", y="salary"))
            + geom_point(color=_PRIMARY, size=3)
            + labs(title="Salary vs experience", x="Years experience", y="Salary ($K)")
            + base_theme
        )

    elif chart == "color_bar":
        df = _dept_df()
        fills = [_PRIMARY if d == "Eng" else _MUTED for d in df["dept"]]
        p = (
            ggplot(df, aes(x="dept", y="count"))
            + geom_col(aes(fill="dept"))
            + scale_fill_manual(values=dict(zip(df["dept"], fills)))
            + labs(title="Highlight one department", y="Postings")
            + theme(legend_position="none")
            + base_theme
        )

    elif chart == "color_line":
        df = _multi_dept_df()
        p = (
            ggplot(df, aes(x="month", y="signups", color="dept", group="dept"))
            + geom_line()
            + geom_point()
            + scale_color_manual(values={"Eng": _PRIMARY, "Sales": _MUTED})
            + labs(title="Sign-ups by department", y="Sign-ups", color="Department")
            + theme(legend_position="top")
            + base_theme
        )

    elif chart == "facet":
        df = _multi_dept_df()
        p = (
            ggplot(df, aes(x="month", y="signups", group=1))
            + geom_line(color=_PRIMARY)
            + geom_point(color=_PRIMARY)
            + facet_wrap("dept")
            + labs(title="Faceted line charts", y="Sign-ups")
            + base_theme
        )

    else:
        df = _dept_df()
        p = ggplot(df, aes(x="dept", y="count")) + geom_col(fill=_PRIMARY) + base_theme

    buf = io.BytesIO()
    p.save(buf, format="png", dpi=120, verbose=False)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("ascii")


def get_topic_demo(topic_id: str) -> dict:
    data = _load_yaml()
    topic = next((t for t in data.get("topics", []) if t.get("id") == topic_id), None)
    if not topic:
        return {}
    chart = topic.get("chart", "bar")
    return {
        "topic_id": topic_id,
        "matplotlib": _render_matplotlib(chart),
        "seaborn": _render_seaborn(chart),
        "plotly": _render_plotly(chart),
        "ggplot": _render_ggplot(chart),
    }


def load_syntax_guide_page() -> dict:
    data = _load_yaml()
    topics = []
    for raw in data.get("topics") or []:
        topic = dict(raw)
        topic["syntax"] = topic.get("syntax") or {}
        topics.append(topic)
    return {
        "intro": (data.get("intro") or "").strip(),
        "libraries": data.get("libraries") or [],
        "topics": topics,
        "topic_count": len(topics),
    }
