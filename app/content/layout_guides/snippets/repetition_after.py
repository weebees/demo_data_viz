import plotly.graph_objects as go
from plotly.subplots import make_subplots

THEME = {
    "primary": "#2563eb",
    "font": "Segoe UI, sans-serif",
    "title_size": 14,
    "axis_color": "#64748b",
}

fig = make_subplots(rows=1, cols=2, subplot_titles=("Sales", "Operations"))

fig.add_trace(go.Bar(x=["A", "B"], y=[12, 19], marker_color=THEME["primary"]), row=1, col=1)
fig.add_trace(go.Bar(x=["A", "B"], y=[8, 14], marker_color=THEME["primary"]), row=1, col=2)

fig.update_layout(
    title=dict(text="Team Dashboard", font=dict(size=THEME["title_size"])),
    font=dict(family=THEME["font"]),
    plot_bgcolor="#fafafa",
    showlegend=False,
    height=360,
)
fig.update_xaxes(showgrid=False, linecolor=THEME["axis_color"])
fig.update_yaxes(gridcolor="#e2e8f0", linecolor=THEME["axis_color"])
fig.show()
