import plotly.express as px

df = px.data.gapminder().query("year == 2007 & continent == 'Europe'").head(8)
fig = px.bar(df, x="country", y="gdpPercap", title="GDP per capita (Europe, 2007)")

fig.update_layout(
  title=dict(font=dict(size=16, family="Segoe UI", color="#0f172a")),
  font=dict(family="Segoe UI", size=11, color="#334155"),
  xaxis=dict(
    title=dict(text="Country", font=dict(size=12, color="#64748b")),
    tickfont=dict(size=10),
  ),
  yaxis=dict(
    title=dict(text="GDP per capita (USD)", font=dict(size=12, color="#64748b")),
    tickfont=dict(size=10, family="Consolas, monospace"),
  ),
)
fig.show()
