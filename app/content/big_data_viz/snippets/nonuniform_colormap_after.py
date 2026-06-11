import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 6000
x = rng.normal(0, 1.2, n)
y = rng.normal(0, 1.2, n)

fig, ax = plt.subplots(figsize=(6, 5))
# Perceptually uniform sequential map
hb = ax.hexbin(x, y, gridsize=30, cmap="viridis", mincnt=1)
fig.colorbar(hb, ax=ax, label="Count")
ax.set_title("Viridis: uniform perceived steps")
plt.show()
