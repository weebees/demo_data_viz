import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

rng = np.random.default_rng(42)
n = 4000
df = pd.DataFrame({
    "x": np.concatenate([rng.normal(2, 1, n // 2), rng.normal(-2, 1, n // 2)]),
    "y": np.concatenate([rng.normal(2, 1, n // 2), rng.normal(-2, 1, n // 2)]),
    "group": ["A"] * (n // 2) + ["B"] * (n // 2),
})

fig, ax = plt.subplots(figsize=(6, 5))
# Opaque markers - overlap hides density and draw order matters
sns.scatterplot(data=df, x="x", y="y", hue="group", alpha=1.0, s=12, ax=ax)
ax.set_title("Opaque scatter: overplotting")
plt.show()
