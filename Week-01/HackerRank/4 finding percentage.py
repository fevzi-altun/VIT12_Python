student_marks = {
    "alpha": [20, 30, 40],
    "beta": [30, 50, 70],
    "gamma": [40, 60, 80],
}
n = len(student_marks)
query_name = "beta"
scores = student_marks[query_name]
average = sum(scores) / len(scores)
print(f"{average:.2f}")

# for _ in range(n):
#     name, *line = student_marks.split()
#     scores = list(map(float, line))
#     student_marks[name] = scores
    