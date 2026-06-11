import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
n = 8000
x = rng.normal(0, 1, n)
y = rng.normal(0, 1, n)

fig, ax = plt.subplots(figsize=(6, 5))
# Moderate alpha still saturates in the dense core
ax.scatter(x, y, alpha=0.25, s=8, c="#2563eb", edgecolors="none")
ax.set_title("Semi-transparent scatter: core saturates")
plt.show()
