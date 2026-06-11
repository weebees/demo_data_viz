import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 8000
x = rng.normal(0, 1, n)
y = rng.normal(0, 1, n)

fig, ax = plt.subplots(figsize=(6, 5))
# Bin first, then map count to color - no alpha stacking
hb = ax.hexbin(x, y, gridsize=35, cmap="Blues", mincnt=1)
fig.colorbar(hb, ax=ax, label="Point count")
ax.set_title("Hexbin: density without saturation")
plt.show()
