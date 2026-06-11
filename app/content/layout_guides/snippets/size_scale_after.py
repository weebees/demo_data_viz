import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(8, 3), gridspec_kw={"width_ratios": [2, 1, 1]})

# Hero metric - largest type
axes[0].axis("off")
axes[0].text(0.5, 0.55, "$4.2M", ha="center", fontsize=28, fontweight="bold", color="#2563eb")
axes[0].text(0.5, 0.22, "Revenue (primary)", ha="center", fontsize=11, color="#64748b")

# Supporting metrics - smaller
for ax, label, value in zip(axes[1:], ["Churn", "NPS"], ["2.1%", "94"]):
    ax.axis("off")
    ax.text(0.5, 0.55, value, ha="center", fontsize=16, fontweight="600")
    ax.text(0.5, 0.25, label, ha="center", fontsize=10, color="#64748b")

fig.suptitle("Executive summary", fontsize=13, fontweight="600", x=0.02, ha="left")
plt.show()
