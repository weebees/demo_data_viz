import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
main = pd.DataFrame({"x": rng.normal(0, 1, 9500), "y": rng.normal(0, 1, 9500)})
rare = pd.DataFrame({"x": rng.normal(6, 0.4, 50), "y": rng.normal(6, 0.4, 50)})
df = pd.concat([main, rare], ignore_index=True)

fig, ax = plt.subplots(figsize=(6, 5))
# Aggregate to bins - rare cluster still visible
hb = ax.hexbin(df["x"], df["y"], gridsize=40, cmap="Blues", mincnt=1)
fig.colorbar(hb, ax=ax, label="Count")
ax.set_title("Hexbin on full data: tail preserved")
plt.show()
