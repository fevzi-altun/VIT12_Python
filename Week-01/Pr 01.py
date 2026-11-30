# Vraag de gebruiker om 3 favoriete films en schoon de tekst op
film_1 = input("Voer je 1e favoriete film in: ").strip().title()
film_2 = input("Voer je 2e favoriete film in: ").strip().title()
film_3 = input("Voer je 3e favoriete film in: ").strip().title()

# Sla de films op in een lijst
favoriete_films = [film_1, film_2, film_3]

# Print de gevraagde gegevens
print("\n--- Jouw Favoriete Films ---")
print("Volledige lijst:", favoriete_films)
print("Eerste film:", favoriete_films[0])
print("Laatste film:", favoriete_films[-1])
print("Aantal films:", len(favoriete_films))