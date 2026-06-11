import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot([1, 2, 3, 4], [12, 15, 11, 18], marker="o", linewidth=2, color="#0f172a")

# Grid and data compete - same visual weight
ax.grid(True, linestyle="-", linewidth=1.0, color="#0f172a")
for spine in ax.spines.values():
    spine.set_linewidth(1.5)
    spine.set_color("#0f172a")

ax.set_title("Active users", fontweight="bold")
plt.show()
