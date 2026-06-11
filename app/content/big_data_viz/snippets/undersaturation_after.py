import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 3000
x = rng.normal(0, 1.5, n)
y = rng.normal(0, 1.5, n)

fig, ax = plt.subplots(figsize=(6, 5))
# Tune alpha to sample size (or use hexbin for very large N)
ax.scatter(x, y, alpha=0.35, s=12, c="#2563eb", edgecolors="none", rasterized=True)
ax.set_title("Alpha=0.35 + rasterized: structure visible")
plt.show()
