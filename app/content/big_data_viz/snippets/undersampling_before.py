import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
# Main mass + small rare cluster (50 points)
main = pd.DataFrame({"x": rng.normal(0, 1, 9500), "y": rng.normal(0, 1, 9500)})
rare = pd.DataFrame({"x": rng.normal(6, 0.4, 50), "y": rng.normal(6, 0.4, 50)})
df = pd.concat([main, rare], ignore_index=True)

# Random 1% sample often drops the rare cluster entirely
sample = df.sample(n=100, random_state=7)

fig, ax = plt.subplots(figsize=(6, 5))
ax.scatter(sample["x"], sample["y"], s=20, c="#2563eb", alpha=0.8)
ax.set_title("Random sample (n=100): rare cluster missing")
plt.show()
