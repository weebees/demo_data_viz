import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
months = np.arange(1, 13)
# Metric varies only slightly around 100
values = 100 + rng.normal(0, 0.4, 12)

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(months, values, marker="o", color="#2563eb")
ax.set_ylim(0, 120)  # Includes zero - variation looks flat
ax.set_xlabel("Month")
ax.set_ylabel("Index")
ax.set_title("Y-axis 0-120: underutilized range")
plt.show()
