import matplotlib.pyplot as plt

quarters = ["Q1", "Q2", "Q3", "Q4"]
values = [40, 52, 78, 61]
peak_i = values.index(max(values))

fig, ax = plt.subplots(figsize=(6, 4))
colors = ["#94a3b8"] * len(values)
colors[peak_i] = "#2563eb"
ax.bar(quarters, values, color=colors)
ax.set_title("Quarterly sign-ups")

# Arrow + highlight guides the eye to the insight
ax.annotate(
    "Peak in Q3",
    xy=(peak_i, values[peak_i]),
    xytext=(peak_i - 0.8, values[peak_i] + 12),
    arrowprops=dict(arrowstyle="->", color="#2563eb", lw=1.5),
    fontsize=11,
    fontweight=600,
    color="#2563eb",
)

plt.show()
