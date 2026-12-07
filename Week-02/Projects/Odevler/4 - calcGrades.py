def calculate_grade(midterm: float, final: float) -> tuple[float, str, bool]:
    """
    Calculates the average, letter grade, and pass/fail status based on
    Midterm (40%) and Final (60%) scores.
    """
    average = round(midterm * 0.40 + final * 0.60, 2)

    if average >= 90:
        letter = "AA"
        passed = True
    elif average >= 85:
        letter = "BA"
        passed = True
    elif average >= 80:
        letter = "BB"
        passed = True
    elif average >= 75:
        letter = "CB"
        passed = True
    elif average >= 70:
        letter = "CC"
        passed = True
    elif average >= 65:
        letter = "DC"
        passed = True
    elif average >= 60:
        letter = "DD"
        passed = True
    elif average >= 50:
        letter = "FD"
        passed = False
    else:
        letter = "FF"
        passed = False

    return average, letter, passed


def get_scores(course_name: str) -> tuple[float, float]:
    """Prompts the user for valid Midterm and Final scores in the 0-100 range."""
    while True:
        try:
            midterm = float(input(f"{course_name} Midterm score (0-100): "))
            final = float(input(f"{course_name} Final score (0-100): "))
            if 0 <= midterm <= 100 and 0 <= final <= 100:
                return midterm, final
            print("Error: Scores must be between 0 and 100. Please try again.")
        except ValueError:
            print("Error: Please enter a valid number.")


def main():
    courses = ["Mathematics", "Physics", "Chemistry"]
    results = []

    for course in courses:
        print(f"\n--- {course} ---")
        midterm, final = get_scores(course)
        average, letter, passed = calculate_grade(midterm, final)
        status = "Passed" if passed else "Failed"
        results.append((course, midterm, final, average, letter, status))

    print("\n=== RESULTS SUMMARY ===")
    for course, midterm, final, average, letter, status in results:
        print(
            f"{course:<12} | Midterm: {midterm:>5.2f} | Final: {final:>5.2f} | "
            f"Average: {average:>5.2f} | Grade: {letter} | Status: {status}"
        )


if __name__ == "__main__":
    main()