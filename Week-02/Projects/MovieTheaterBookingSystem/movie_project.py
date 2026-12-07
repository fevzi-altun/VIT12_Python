from functools import reduce

# 1. Fixed Fee Rates (Tuple: ordered, immutable sequence)
FEE_RATES = (0.05, 0.02, 0.01)  # 5% service, 2% booking, 1% city tax

# 2. Snack Bar Menu (Dictionary)
snack_menu = {
    "Popcorn (Large)": 6.00,
    "Cola": 3.50,
    "Nachos": 5.50,
    "Water": 2.00,
}

# 3. Movies Dictionary (Seeded with one sample movie)
movies = {
    "Galaxy Quest 2": {
        "genres": {"Sci-Fi", "Comedy"},  # Set: unique genres only
        "showtimes": [
            ("19:30", 10.00, 50),        # Tuple: (start_time, price, seats_left)
            ("22:00", 12.00, 30),
        ],
        "tickets_sold": 0,
    }
}

# 4. Customer History Dictionary
customers = {
    "Ahmet Yılmaz": [],  # List of past orders per customer
}


def add_movie(movies_dict, title, genres_list, showtimes_list):
    """
    Add a new movie to the system.
    - title: str (Movie title)
    - genres_list: list (e.g., ["Action", "Sci-Fi", "Action"])
    - showtimes_list: list of tuples (e.g., [("18:00", 8.50, 40)])
    """
    clean_title = title.strip()
    if not clean_title:
        print("Error: Movie title cannot be empty.")
        return False

    if clean_title in movies_dict:
        print(f"Error: '{clean_title}' is already in the system.")
        return False

    unique_genres = {genre.strip() for genre in genres_list if genre.strip()}
    if not unique_genres:
        print("Error: At least one valid genre is required.")
        return False

    movies_dict[clean_title] = {
        "genres": unique_genres,
        "showtimes": list(showtimes_list),
        "tickets_sold": 0,
    }
    return True
def find_movies_by_max_price(movies_dict, max_price):
    """
    Return a list of movie titles that have at least one showtime
    with a ticket price less than or equal to max_price.
    """
    if max_price < 0:
        return []

    matching_items = filter(
        lambda item: any(showtime[1] <= max_price for showtime in item[1]["showtimes"]),
        movies_dict.items(),
    )
    return list(map(lambda item: item[0], matching_items))

def find_movies_by_genre(movies_dict, genre):
    """
    Return a list of movie titles matching the given genre (case-insensitive).
    """
    target = genre.strip().lower()
    if not target:
        return []

    matching_items = filter(
        lambda item: any(g.lower() == target for g in item[1]["genres"]),
        movies_dict.items(),
    )

    return list(map(lambda item: item[0], matching_items))

# Test call adding a new movie with a duplicate genre ("Action") and two showtimes
added = add_movie(
    movies,
    "Starlight Express",
    ["Action", "Adventure", "Action"],
    [("17:00", 8.50, 40), ("20:15", 11.00, 35)],
)
print("Added Starlight Express:", added)
print("Genres stored:", movies["Starlight Express"]["genres"])
print(find_movies_by_genre(movies, "comedy"))
print(find_movies_by_genre(movies, "Horror"))
print(find_movies_by_max_price(movies, 9.00))   # ['Starlight Express'] (if added with $8.50 showtime)
print(find_movies_by_max_price(movies, 10.00))  # ['Galaxy Quest 2', 'Starlight Express']
print(find_movies_by_max_price(movies, 5.00))   # [] -> caller can print "No results found."