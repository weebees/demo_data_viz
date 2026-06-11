import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 5), sharex=True)

ax1.bar(["Q1", "Q2", "Q3"], [42, 55, 48], color="#3b82f6")
ax1.set_title("Revenue", loc="left", fontsize=11, fontweight=600)
ax1.set_ylabel("M USD")

ax2.bar(["Q1", "Q2", "Q3"], [2.1, 1.9, 2.4], color="#ef4444")
ax2.set_title("Churn %", loc="left", fontsize=11, fontweight=600)
ax2.set_ylabel("%")

# Shared left edge + equal padding via constrained_layout
fig.subplots_adjust(left=0.12, right=0.96, top=0.92, bottom=0.1, hspace=0.35)
plt.show()
