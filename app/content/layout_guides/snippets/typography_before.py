import plotly.express as px

df = px.data.gapminder().query("year == 2007 & continent == 'Europe'").head(8)
fig = px.bar(df, x="country", y="gdpPercap", title="GDP per capita")

# One font size for everything - flat hierarchy
fig.update_layout(
  font=dict(size=14),
  xaxis_title="country",
  yaxis_title="gdpPercap",
)
fig.show()
