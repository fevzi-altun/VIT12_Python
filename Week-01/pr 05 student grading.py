# Practice dictionaries, lists, loops, and averages.
# •	Ask the user for at least 3 students.
# •	Each student gets 3 grades.
# •	Store in a dictionary:
# •	students = {
# •	    "Ali": [80, 90, 70],
# •	    "Ayşe": [85, 75, 95],
# •	    "Mehmet": [60, 70, 65]
# •	}
# •	Print each student’s average.
# •	Extra: Show the student with the highest average.
# ________________________________________
# Vraag het aantal leerlingen (minimaal 3) en vang ongeldige invoer op
while True:
    try:
        student_count = int(input("Hoeveel leerlingen wil je invoeren? (minimaal 3): ").strip())
        if student_count >= 3:
            break
        print("Voer minimaal 3 leerlingen in.")
    except ValueError:
        print("Ongeldige invoer. Voer een heel getal in.")

# Dictionary waarin de leerlingnaam gekoppeld is aan een lijst met cijfers
students = {}

for i in range(1, student_count + 1):
    # Vraag een geldige (niet-lege) naam voor de leerling
    while True:
        name = input(f"Naam van leerling {i}: ").strip()
        if name != "":
            break
        print("Naam mag niet leeg zijn.")

    grades = []
    # Vraag 3 cijfers voor deze leerling
    for j in range(1, 4):
        while True:
            try:
                grade = (input(f"Cijfer {j} voor {name}: "))
                grade = float(grade.strip().replace(",", "."))
                if grade >=0.0 and grade <=100.0:
                    grades.append(grade)
                    break
                else:
                    print("Ongeldige invoer. Voer een geldig getal in (bijv. 80 of 85.5).")
            except ValueError:
                print("Ongeldige invoer. Voer een geldig getal in (bijv. 80 of 85.5).")

    students[name] = grades

# Bereken en toon het gemiddelde per leerling, en houd de hoogste bij
print("\n--- Gemiddelden per leerling ---")
top_student = None
highest_average = None

for name, grades in students.items():
    average = sum(grades) / len(grades)
    print(f"{name}: {average:.2f} (cijfers: {grades})")

    if highest_average is None or average > highest_average:
        highest_average = average
        top_student = name

# Extra: toon de leerling met het hoogste gemiddelde
if top_student is not None:
    print(f"\nHoogste gemiddelde: {top_student} met {highest_average:.2f}")