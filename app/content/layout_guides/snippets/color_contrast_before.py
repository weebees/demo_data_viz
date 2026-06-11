import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(0)
x = np.sort(rng.random(50) * 40)
y = 0.5 * x**2 - 8 * x + rng.normal(0, 50, 50)

fig, ax = plt.subplots(figsize=(6, 4))
ax.scatter(x, y, color="black", s=40)
ax.plot(x, np.polyval(np.polyfit(x, y, 2), x), color="black", linewidth=2)

# Heavy grid - competes with the data (Module 4 Lecture 2 default)
ax.grid(True, linestyle="-", linewidth=1, color="black")
ax.set_title("Trend with noise")
plt.show()
