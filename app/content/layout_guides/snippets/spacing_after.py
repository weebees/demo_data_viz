import matplotlib.pyplot as plt

fig, axes = plt.subplots(2, 2, figsize=(7, 6), constrained_layout=True)

for ax in axes.flat:
  ax.plot([1, 2, 3], [2, 4, 3], marker="o", color="#2563eb")
  ax.set_title("Metric", fontsize=11, fontweight=600, pad=10)
  ax.margins(x=0.05)

fig.suptitle("Dashboard with breathing room", fontsize=13, fontweight=600)
# constrained_layout adds consistent gutters automatically
plt.show()
