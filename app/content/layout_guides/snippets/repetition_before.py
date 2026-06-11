import plotly.graph_objects as go
from plotly.subplots import make_subplots

fig = make_subplots(rows=1, cols=2, subplot_titles=("Sales", "Operations"))

# Every chart picks its own colors - feels like unrelated exports
fig.add_trace(go.Bar(x=["A", "B"], y=[12, 19], marker_color="#e6194b"), row=1, col=1)
fig.add_trace(go.Bar(x=["A", "B"], y=[8, 14], marker_color="#3cb44b"), row=1, col=2)

fig.update_layout(
    title="Team Dashboard",
    font=dict(family="Georgia", size=14),
    showlegend=False,
    height=360,
)
fig.show()
