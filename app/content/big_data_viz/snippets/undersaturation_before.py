import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 3000
x = rng.normal(0, 1.5, n)
y = rng.normal(0, 1.5, n)

fig, ax = plt.subplots(figsize=(6, 5))
# Alpha far too low - everything looks like noise
ax.scatter(x, y, alpha=0.02, s=10, c="#2563eb", edgecolors="none")
ax.set_title("Alpha=0.02: undersaturated, no structure")
plt.show()
