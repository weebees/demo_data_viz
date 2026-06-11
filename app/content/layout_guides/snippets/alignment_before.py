import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 5))

# Each panel uses different manual offsets - nothing lines up
ax1.bar(["Q1", "Q2", "Q3"], [42, 55, 48], color="#3b82f6")
ax1.set_title("Revenue", loc="left", x=0.08)
ax1.set_position([0.18, 0.55, 0.72, 0.35])  # ad-hoc nudge

ax2.bar(["Q1", "Q2", "Q3"], [2.1, 1.9, 2.4], color="#ef4444")
ax2.set_title("Churn %", loc="center")       # different title alignment
ax2.set_position([0.05, 0.08, 0.80, 0.35])

plt.show()
