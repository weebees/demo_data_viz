import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
months = np.arange(1, 13)
values = 100 + rng.normal(0, 0.4, 12)

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(months, values, marker="o", color="#2563eb")
# Zoom to meaningful range (not starting at zero)
ax.set_ylim(98.5, 101.5)
ax.set_xlabel("Month")
ax.set_ylabel("Index")
ax.set_title("Zoomed axis: variation visible")
plt.show()
