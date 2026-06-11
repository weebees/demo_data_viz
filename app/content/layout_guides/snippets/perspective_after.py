import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6, 4))

# Background layer: muted grid (low z-order)
ax.grid(True, linestyle="-.", linewidth=0.5, color="#cbd5e1", zorder=0)
for spine in ax.spines.values():
    spine.set_color("#e2e8f0")
    spine.set_linewidth(0.8)

# Foreground layer: data on top
ax.plot(
    [1, 2, 3, 4], [12, 15, 11, 18],
    marker="o", linewidth=2.5, color="#2563eb", zorder=3,
)
ax.set_title("Active users", fontweight=600, color="#0f172a")
plt.show()
