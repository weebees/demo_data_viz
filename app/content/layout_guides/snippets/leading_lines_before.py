import matplotlib.pyplot as plt

quarters = ["Q1", "Q2", "Q3", "Q4"]
values = [40, 52, 78, 61]

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(quarters, values, color="#94a3b8")
ax.set_title("Quarterly sign-ups")

# Floating label - no visual connection to the peak bar
ax.text(0.55, 0.88, "Peak in Q3", transform=ax.transAxes, fontsize=11)

plt.show()
