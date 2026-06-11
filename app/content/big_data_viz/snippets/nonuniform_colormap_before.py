import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 6000
x = rng.normal(0, 1.2, n)
y = rng.normal(0, 1.2, n)

fig, ax = plt.subplots(figsize=(6, 5))
# Jet/rainbow: equal numeric steps do not look equal
hb = ax.hexbin(x, y, gridsize=30, cmap="jet", mincnt=1)
fig.colorbar(hb, ax=ax, label="Count")
ax.set_title("Jet colormap: perceptual banding")
plt.show()
