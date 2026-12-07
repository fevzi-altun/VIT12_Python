import pprint
from functools import reduce

# --- STAGE 1: DATA STRUCTURES ---
FEE_RATES = (0.05, 0.02, 0.01)

snack_menu = {
    "Popcorn (Large)": 6.00,
    "Cola": 3.50,
    "Nachos": 5.50,
    "Water": 2.00,
}

movies = {
    "Galaxy Quest 2": {
        "genres": {"Sci-Fi", "Comedy"},
        "showtimes": [
            ("19:30", 10.00, 50),
            ("22:00", 12.00, 30),
        ],
        "tickets_sold": 0,
    }
}

customers = {
    "Ahmet Yılmaz": [],
}


def add_movie(movies_dict, title, genres_list, showtimes_list):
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


# --- STAGE 2: FINDING MOVIES ---
def find_movies_by_genre(movies_dict, genre):
    target = genre.strip().lower()
    if not target:
        return []

    matching_items = filter(
        lambda item: any(g.lower() == target for g in item[1]["genres"]),
        movies_dict.items(),
    )
    return list(map(lambda item: item[0], matching_items))


def find_movies_by_max_price(movies_dict, max_price):
    if max_price < 0:
        return []

    matching_items = filter(
        lambda item: any(showtime[1] <= max_price for showtime in item[1]["showtimes"]),
        movies_dict.items(),
    )
    return list(map(lambda item: item[0], matching_items))


# --- STAGE 3: BOOKING & SNACKS ---
def create_order(customer_name, customers_dict):
    cleaned = customer_name.strip().lower()
    matched_name = next(
        (name for name in customers_dict if name.lower() == cleaned),
        None,
    )
    if matched_name is None:
        print(f"Error: Customer '{customer_name}' not found.")
        return None

    return {
        "customer": matched_name,
        "movie": None,
        "showtime_idx": None,
        "tickets": 0,
        "snacks": [],
    }


def book_tickets(order, movies_dict, movie_title, showtime_index, num_tickets):
    if order is None:
        print("Error: No active order.")
        return False

    cleaned_title = movie_title.strip().lower()
    matched_movie = next(
        (title for title in movies_dict if title.lower() == cleaned_title),
        None,
    )
    if matched_movie is None:
        print(f"Error: Movie '{movie_title}' not found.")
        return False

    if not isinstance(num_tickets, int) or num_tickets <= 0:
        print("Error: Ticket count must be a positive whole number.")
        return False

    showtimes = movies_dict[matched_movie]["showtimes"]
    if not isinstance(showtime_index, int) or not (0 <= showtime_index < len(showtimes)):
        print("Error: Invalid showtime selection.")
        return False

    _start_time, _price, seats_left = showtimes[showtime_index]
    if num_tickets > seats_left:
        print(
            f"Error: Not enough seats available ({seats_left} left for '{matched_movie}')."
        )
        return False

    order["movie"] = matched_movie
    order["showtime_idx"] = showtime_index
    order["tickets"] = num_tickets
    return True


def add_snack_to_order(order, snack_menu_dict, item_name, quantity):
    if order is None:
        print("Error: No active order.")
        return False

    cleaned_item = item_name.strip().lower()
    matched_item = next(
        (snack for snack in snack_menu_dict if snack.lower() == cleaned_item),
        None,
    )
    if matched_item is None:
        print(f"Error: Snack '{item_name}' is not on the menu.")
        return False

    if not isinstance(quantity, int) or quantity <= 0:
        print("Error: Snack quantity must be a positive whole number.")
        return False

    unit_price = snack_menu_dict[matched_item]
    order["snacks"].append((matched_item, quantity, unit_price))
    return True


def print_all_objects(fee_rates, menu, movies_dict, customers_dict, active_order):
    """Print the contents of all main data structures during testing."""
    print("\n" + "=" * 50)
    print("CURRENT STATE OF ALL OBJECTS")
    print("=" * 50)

    print("\n--- FEE_RATES (tuple) ---")
    print(fee_rates)

    print("\n--- snack_menu (dict) ---")
    pprint.pprint(menu)

    print("\n--- movies (dict) ---")
    pprint.pprint(movies_dict)

    print("\n--- customers (dict) ---")
    pprint.pprint(customers_dict)

    print("\n--- active_order (dict) ---")
    pprint.pprint(active_order)
    print("=" * 50 + "\n")


# --- TEST SUITE ---
if __name__ == "__main__":
    print("1. Adding movie...")
    assert add_movie(
        movies,
        "Starlight Express",
        ["Action", "Adventure", "Action"],
        [("17:00", 8.50, 40), ("20:15", 11.00, 35)],
    ) is True
    assert movies["Starlight Express"]["genres"] == {"Action", "Adventure"}

    print("2. Searching movies...")
    assert find_movies_by_genre(movies, "comedy") == ["Galaxy Quest 2"]
    assert find_movies_by_genre(movies, "Horror") == []
    assert find_movies_by_max_price(movies, 9.00) == ["Starlight Express"]

    print("3. Creating order & error cases...")
    assert create_order("Unknown Person", customers) is None
    order = create_order("ahmet yılmaz", customers)
    assert order is not None and order["customer"] == "Ahmet Yılmaz"

    # Overbooking attempt should fail cleanly
    assert book_tickets(order, movies, "Galaxy Quest 2", 0, 999) is False

    # Valid booking + snacks
    assert book_tickets(order, movies, "Galaxy Quest 2", 0, 2) is True
    assert add_snack_to_order(order, snack_menu, "Popcorn (Large)", 1) is True
    assert add_snack_to_order(order, snack_menu, "Cola", 2) is True

    # Print all created/updated objects
    print_all_objects(FEE_RATES, snack_menu, movies, customers, order)

    print("All Stage 1-3 checks passed!")