import matplotlib.pyplot as plt

depts = ["Eng", "Sales", "Finance", "HR"]
salaries = [142, 98, 112, 87]
highlight = "Eng"

fig, ax = plt.subplots(figsize=(6, 4))
colors = ["#2563eb" if d == highlight else "#94a3b8" for d in depts]
bars = ax.bar(depts, salaries, color=colors)
ax.set_title("Average salary by department")

# Direct labels on bars - no distant legend needed
for bar, val in zip(bars, salaries):
  ax.text(
    bar.get_x() + bar.get_width() / 2,
    bar.get_height() + 2,
    f"${val}K",
    ha="center",
    fontsize=10,
    fontweight=600,
  )

plt.show()
