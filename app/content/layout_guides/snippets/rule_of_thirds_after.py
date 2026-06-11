import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(7, 5))
ax.plot([1, 2, 3, 4], [10, 14, 13, 18], marker="o", color="#2563eb")
ax.set_title("Revenue trend", loc="left", pad=12)

# Place hero metric near top-left power point (~1/3 from left, 2/3 from top)
fig.text(0.08, 0.82, "$4.2M", fontsize=26, fontweight="bold", color="#0f172a")
fig.text(0.08, 0.76, "YTD revenue", fontsize=10, color="#64748b")

# Optional: draw thirds guides while designing (remove for final export)
for x in [1/3, 2/3]:
    ax.axvline(x=x, color="#cbd5e1", lw=0.8, linestyle="--", transform=ax.transAxes)
for y in [1/3, 2/3]:
    ax.axhline(y=y, color="#cbd5e1", lw=0.8, linestyle="--", transform=ax.transAxes)

plt.show()
