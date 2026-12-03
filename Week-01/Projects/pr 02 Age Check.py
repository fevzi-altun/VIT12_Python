# Vraag netjes om een heel getal en vang ongeldige invoer op met try-except
while True:
    age_input = input("Hoe oud ben je? ").strip()
    try:
        age = int(age_input)
        break
    except ValueError:
        print("Ongeldige invoer. Voer een heel getal in (bijv. 25).")

# Controleer de voorwaarde voor 18 jaar
if age < 18:
    print("You are not an adult")
else:
    print("You are an adult")

# Vraag het geboortejaar totdat een geldig geheel getal is ingevoerd
while True:
    birth_year_input = input("Wat is je geboortejaar? ").strip()
    try:
        birth_year = int(birth_year_input)
        break
    except ValueError:
        print("Ongeldige invoer. Voer een geldig jaar in (bijv. 1995).")

# Bereken de leeftijd op basis van 2025
calculated_age = 2025 - birth_year
print("Jouw berekende leeftijd in 2025 is:", calculated_age)