import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
x = np.sort(rng.random(50) * 40)
y = 0.5 * x**2 - 8 * x + rng.normal(0, 50, 50)

fig, ax = plt.subplots(figsize=(6, 4))
ax.scatter(x, y, color="#0f172a", s=40, zorder=3)
ax.plot(x, np.polyval(np.polyfit(x, y, 2), x), color="#0f172a", linewidth=2, zorder=3)

# Muted grid - data moves to the foreground
ax.grid(True, linestyle="-.", linewidth=0.5, color="#cbcbcb", zorder=0)
for spine in ax.spines.values():
    spine.set_color("#e2e8f0")
ax.set_title("Trend with noise")
plt.show()
