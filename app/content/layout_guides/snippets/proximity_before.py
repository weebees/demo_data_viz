import matplotlib.pyplot as plt

depts = ["Eng", "Sales", "Finance", "HR"]
salaries = [142, 98, 112, 87]

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(depts, salaries, color="#94a3b8")
ax.set_title("Average salary by department")

# Legend far outside the plot - viewer must connect label to bar
ax.legend(["All departments"], loc="lower center", bbox_to_anchor=(0.5, -0.28))

plt.show()
