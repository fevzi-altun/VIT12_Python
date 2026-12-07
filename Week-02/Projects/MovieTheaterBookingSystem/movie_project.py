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
    # TODO 1: If a movie with this title already exists in movies_dict,
    # print a clear message and return False.

    # TODO 2: Convert genres_list into a set so duplicate genres are removed.

    # TODO 3: Store {"genres": ..., "showtimes": ..., "tickets_sold": 0}
    # under movies_dict[title] and return True.
    pass


# TODO 4: Call add_movie to add one new movie with at least 2 genres and 2 showtimes.