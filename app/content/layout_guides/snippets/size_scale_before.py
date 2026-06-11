import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(8, 3))
metrics = [("Revenue", "$4.2M"), ("Churn", "2.1%"), ("NPS", "94")]

for ax, (label, value) in zip(axes, metrics):
    ax.axis("off")
    # Every KPI uses the same size - nothing is primary
    ax.text(0.5, 0.55, value, ha="center", fontsize=18, fontweight="bold")
    ax.text(0.5, 0.25, label, ha="center", fontsize=18, fontweight="bold")

fig.suptitle("Executive summary", fontsize=18, fontweight="bold")
plt.show()
