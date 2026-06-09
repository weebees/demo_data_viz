"""Plotly figure helpers."""
import plotly.graph_objects as go


def fig_to_json(fig) -> str:
    return fig.to_json()


def kpi_card(label: str, value, prior, fmt=".0f", prefix="", suffix="", prior_label="Prior") -> dict:
    try:
        v = float(value) if value is not None else 0
        p = float(prior) if prior is not None else 0
        if p != 0:
            pct = ((v - p) / abs(p)) * 100
        else:
            pct = 0 if v == 0 else 100
    except (TypeError, ValueError):
        v, p, pct = 0, 0, 0

    if fmt == "pct":
        display = f"{v:.1f}%"
        prior_display = f"{p:.1f}%"
    elif fmt == "currency":
        display = f"${v:,.0f}"
        prior_display = f"${p:,.0f}"
    else:
        display = f"{prefix}{v:{fmt}}{suffix}"
        prior_display = f"{prefix}{p:{fmt}}{suffix}"

    return {
        "label": label,
        "value": display,
        "prior": prior_display,
        "prior_label": prior_label,
        "pct_change": round(pct, 1),
        "direction": "up" if pct >= 0 else "down",
    }


CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Segoe UI, system-ui, sans-serif", size=12),
    autosize=True,
)


def apply_layout(fig, title: str, *, height: int = 340, b_margin: int = 55, r_margin: int = 24):
    """Consistent layout that stays inside dashboard cards."""
    fig.update_layout(
        title=title,
        height=height,
        margin=dict(l=56, r=r_margin, t=56, b=b_margin),
        **CHART_LAYOUT,
    )
    fig.update_xaxes(automargin=True, tickfont=dict(size=11))
    fig.update_yaxes(automargin=True, tickfont=dict(size=11))
    return fig
