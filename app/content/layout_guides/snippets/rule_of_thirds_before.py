import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(7, 5))
ax.plot([1, 2, 3, 4], [10, 14, 13, 18], marker="o", color="#2563eb")
ax.set_title("Revenue trend", loc="center")  # default: dead center

# KPI callout also centered - static, no focal tension
fig.text(0.5, 0.5, "$4.2M", ha="center", va="center", fontsize=28, fontweight="bold")

plt.show()
