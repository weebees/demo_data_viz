import matplotlib.pyplot as plt

fig, axes = plt.subplots(2, 2, figsize=(7, 6))

for ax in axes.flat:
  ax.plot([1, 2, 3], [2, 4, 3], marker="o")
  ax.set_title("Metric", fontsize=9)

# Panels crushed together - titles and ticks collide
plt.subplots_adjust(hspace=0.08, wspace=0.08, top=0.92)
fig.suptitle("Cramped dashboard", fontsize=12)
plt.show()
