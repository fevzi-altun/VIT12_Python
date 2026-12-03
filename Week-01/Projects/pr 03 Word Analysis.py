# Vraag de gebruiker om een zin totdat er een geldige tekst is ingevoerd
while True:
    sentence = input("Voer een zin in: ").strip()
    if sentence != "":
        break
    print("Lege invoer. Voer ten minste een woord in.")

# Tel het aantal tekens zonder spaties (met een loop en voorwaarde)
char_count_no_spaces = 0
for char in sentence:
    if char != " ":
        char_count_no_spaces += 1

# Splits de zin in woorden (lijst) en verwijder basisleestekens voor de analyse
raw_words = sentence.split()
cleaned_words = []
for word in raw_words:
    clean_word = word.strip(".,!?;:\"'()").lower()
    if clean_word != "":
        cleaned_words.append(clean_word)

# Bereken het totaal aantal woorden en verzamel unieke woorden in een set
word_count = len(cleaned_words)
unique_words = set(cleaned_words)

# Zoek het langste woord met een loop en voorwaarde
longest_word = ""
for word in cleaned_words:
    if len(word) > len(longest_word):
        longest_word = word

# Druk de resultaten af
print("\n--- Analyse van de zin ---")
print("Aantal tekens (zonder spaties):", char_count_no_spaces)
print("Aantal woorden:", word_count)
print("Unieke woorden:", unique_words)
print("Aantal unieke woorden:", len(unique_words))
print("Langste woord:", longest_word if longest_word else "Geen")