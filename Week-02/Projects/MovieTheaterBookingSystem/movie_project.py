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

def calculate_subtotals(order, movies_dict):
    """
    Compute ticket subtotal, snack subtotal (using map/lambda/reduce),
    and combined subtotal for an order.
    """
    ticket_subtotal = 0.0
    if order.get("movie") and order.get("showtime_idx") is not None and order.get("tickets", 0) > 0:
        _start_time, ticket_price, _seats_left = movies_dict[order["movie"]]["showtimes"][
            order["showtime_idx"]
        ]
        ticket_subtotal = order["tickets"] * ticket_price

    snack_line_totals = list(
        map(lambda snack: snack[1] * snack[2], order.get("snacks", []))
    )
    snack_subtotal = (
        reduce(lambda acc, line_total: acc + line_total, snack_line_totals, 0.0)
        if snack_line_totals
        else 0.0
    )

    subtotal = ticket_subtotal + snack_subtotal
    return {
        "ticket_subtotal": ticket_subtotal,
        "snack_subtotal": snack_subtotal,
        "subtotal": subtotal,
    }


def apply_fees_recursive(amount, rates, fee_index=0, breakdown=None):
    """
    Recursively apply each fee rate in `rates` to the running total:
    new_amount = running_amount * (1 + rate).
    Returns (final_total, breakdown_list).
    """
    if breakdown is None:
        breakdown = []

    # Base case: all fee rates have been applied
    if fee_index >= len(rates):
        return amount, breakdown

    rate = rates[fee_index]
    fee_amount = amount * rate
    updated_amount = amount + fee_amount
    breakdown.append((rate, fee_amount, updated_amount))

    # Recursive step: pass updated running total and next index
    return apply_fees_recursive(updated_amount, rates, fee_index + 1, breakdown)


def checkout_order(order, movies_dict, customers_dict, fee_rates=FEE_RATES):
    """
    Finalize the order: update seat counts & tickets_sold, compute totals/fees,
    save to customer history, and print a formatted receipt.
    """
    if order is None:
        print("Error: No active order to check out.")
        return None

    has_tickets = (
        order.get("movie") is not None
        and order.get("showtime_idx") is not None
        and order.get("tickets", 0) > 0
    )
    has_snacks = len(order.get("snacks", [])) > 0

    if not has_tickets and not has_snacks:
        print("Error: Order is empty. Book tickets or add snacks first.")
        return None

    # Update seats_left and tickets_sold if tickets were booked
    showtime_info = None
    if has_tickets:
        movie_title = order["movie"]
        showtime_idx = order["showtime_idx"]
        num_tickets = order["tickets"]
        showtimes = movies_dict[movie_title]["showtimes"]
        start_time, price, seats_left = showtimes[showtime_idx]

        if num_tickets > seats_left:
            print(f"Error: Seats changed; only {seats_left} left for '{movie_title}'.")
            return None

        showtimes[showtime_idx] = (start_time, price, seats_left - num_tickets)
        movies_dict[movie_title]["tickets_sold"] += num_tickets
        showtime_info = (start_time, price)

    subtotals = calculate_subtotals(order, movies_dict)
    final_total, fee_breakdown = apply_fees_recursive(subtotals["subtotal"], fee_rates)

    receipt_record = {
        "customer": order["customer"],
        "movie": order["movie"],
        "showtime": showtime_info[0] if showtime_info else None,
        "tickets": order["tickets"],
        "snacks": list(order["snacks"]),
        "ticket_subtotal": round(subtotals["ticket_subtotal"], 2),
        "snack_subtotal": round(subtotals["snack_subtotal"], 2),
        "subtotal": round(subtotals["subtotal"], 2),
        "fees": [
            {
                "rate": rate,
                "amount": round(fee_amt, 2),
                "running_total": round(run_tot, 2),
            }
            for rate, fee_amt, run_tot in fee_breakdown
        ],
        "total": round(final_total, 2),
    }

    customers_dict[order["customer"]].append(receipt_record)
    print_receipt(receipt_record)
    return receipt_record


def print_receipt(receipt):
    """Print a clean, column-aligned receipt."""
    line_width = 48
    print("\n" + "=" * line_width)
    print(f"{'CINEMA & SNACK BAR RECEIPT':^{line_width}}")
    print("=" * line_width)
    print(f"{'Customer:':<16}{receipt['customer']}")

    if receipt["movie"]:
        print(f"{'Movie:':<16}{receipt['movie']} ({receipt['showtime']})")
        print(
            f"{'Tickets:':<16}{receipt['tickets']} x "
            f"${receipt['ticket_subtotal'] / receipt['tickets']:.2f}"
            f"{'':>10}${receipt['ticket_subtotal']:>6.2f}"
        )

    for item_name, qty, unit_price in receipt["snacks"]:
        line_total = qty * unit_price
        label = f"{item_name} (x{qty})"
        print(f"{label:<28}${unit_price:>5.2f}  ${line_total:>6.2f}")

    print("-" * line_width)
    print(f"{'Subtotal':<38}${receipt['subtotal']:>8.2f}")

    fee_labels = ["Service Fee", "Booking Fee", "City Tax"]
    for idx, fee in enumerate(receipt["fees"]):
        label = fee_labels[idx] if idx < len(fee_labels) else f"Fee {idx + 1}"
        pct = fee["rate"] * 100
        full_label = f"{label} ({pct:.0f}%)"
        print(f"{full_label:<38}${fee['amount']:>8.2f}")

    print("=" * line_width)
    print(f"{'TOTAL DUE':<38}${receipt['total']:>8.2f}")
    print("=" * line_width + "\n")


def view_customer_history(customers_dict, customer_name):
    """
    Display past orders for the specified customer.
    Prints a warning if the customer is not found.
    """
    cleaned = customer_name.strip().lower()
    matched_name = next(
        (name for name in customers_dict if name.lower() == cleaned),
        None,
    )
    if matched_name is None:
        print(f"Error: Customer '{customer_name}' not found.")
        return False

    customer_orders = customers_dict[matched_name]
    if not customer_orders:
        print(f"{matched_name} has no previous orders.")
        return True

    print(f"\n--- Order History for {matched_name} ---")
    for idx, order in enumerate(customer_orders, start=1):
        movie_info = (
            f"{order['movie']} ({order['showtime']}) - {order['tickets']} ticket(s)"
            if order.get("movie")
            else "No tickets"
        )
        snacks_info = (
            ", ".join(f"{name} x{qty}" for name, qty, _price in order.get("snacks", []))
            if order.get("snacks")
            else "No snacks"
        )
        print(
            f"{idx}. {movie_info} | Snacks: {snacks_info} | Total: ${order['total']:.2f}"
        )
    return True


def generate_popularity_report(movies_dict):
    """
    Sort movies by total tickets sold in descending order
    and print the popularity report.
    """
    ranked_movies = sorted(
        movies_dict.items(),
        key=lambda item: item[1].get("tickets_sold", 0),
        reverse=True,
    )

def read_int(prompt):
    """Safely read an integer from user input; return None on invalid input."""
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        print("Error: Please enter a valid whole number.")
        return None


def read_float(prompt):
    """Safely read a floating-point number from user input; return None on invalid input."""
    raw = input(prompt).strip()
    try:
        return float(raw)
    except ValueError:
        print("Error: Please enter a valid number (e.g., 9.50).")
        return None


def parse_showtimes_input(raw_showtimes):
    """
    Parse showtimes formatted as '18:00,8.50,40; 21:00,11.00,30'
    into a list of (start_time, price, seats_left) tuples.
    Returns None if any entry is malformed.
    """
    entries = [part.strip() for part in raw_showtimes.split(";") if part.strip()]
    if not entries:
        print("Error: Please enter at least one showtime.")
        return None

    parsed = []
    for entry in entries:
        fields = [f.strip() for f in entry.split(",")]
        if len(fields) != 3:
            print(
                f"Error: Invalid showtime format '{entry}'. Use HH:MM,price,seats."
            )
            return None

        start_time, price_str, seats_str = fields
        if not start_time:
            print("Error: Showtime start time cannot be empty.")
            return None

        try:
            price = float(price_str)
            seats = int(seats_str)
        except ValueError:
            print(
                f"Error: Price and seat count must be valid numbers in '{entry}'."
            )
            return None

        if price < 0 or seats <= 0:
            print(
                f"Error: Price must be >= 0 and seats must be > 0 in '{entry}'."
            )
            return None

        parsed.append((start_time, price, seats))

    return parsed


def display_movies_summary(movies_dict):
    """Print available movies and their showtimes for staff reference."""
    if not movies_dict:
        print("No movies currently in the system.")
        return

    print("\n--- Currently Showing ---")
    for title, info in movies_dict.items():
        genres_str = ", ".join(sorted(info["genres"]))
        print(f"* {title} [{genres_str}] (Tickets sold: {info['tickets_sold']})")
        for idx, (time_str, price, seats) in enumerate(info["showtimes"]):
            print(f"    [{idx}] {time_str} - ${price:.2f} ({seats} seats left)")


def display_snack_menu(menu_dict):
    """Print available snack bar items and prices."""
    print("\n--- Snack Bar Menu ---")
    for item, price in menu_dict.items():
        print(f"* {item}: ${price:.2f}")

def register_customer(customers_dict, customer_name):
    """Register a new customer in customers_dict with an empty order history."""
    cleaned_name = customer_name.strip()
    if not cleaned_name:
        print("Error: Customer name cannot be empty.")
        return False

    existing = next(
        (name for name in customers_dict if name.lower() == cleaned_name.lower()),
        None,
    )
    if existing is not None:
        print(f"Error: Customer '{existing}' is already registered.")
        return False

    customers_dict[cleaned_name] = []
    print(f"Customer '{cleaned_name}' registered successfully.")
    return True


def run_console_menu(
    movies_dict=movies,
    snack_menu_dict=snack_menu,
    customers_dict=customers,
    fee_rates=FEE_RATES,
):
    """Run the interactive front-desk console menu."""
    active_order = None

    while True:
        print("\n" + "=" * 48)
        print("DOWNTOWN CINEMA - FRONT DESK SYSTEM")
        print("=" * 48)
        if active_order:
            movie_label = active_order["movie"] or "None selected"
            print(
                f"Active Order: {active_order['customer']} | "
                f"Movie: {movie_label} | Tickets: {active_order['tickets']} | "
                f"Snacks: {len(active_order['snacks'])} item(s)"
            )
        else:
            print("Active Order: None")

        print("1. Add Movie")
        print("2. Find Movies by Genre")
        print("3. Find Movies by Max Price")
        print("4. Register New Customer")
        print("5. Start New Order")
        print("6. Book Tickets")
        print("7. Add Snack to Order")
        print("8. Checkout Order")
        print("9. View Customer History")
        print("10. Popularity Report")
        print("0. Exit")

        choice = input("Select an option: ").strip()

        try:
            if choice == "1":
                title = input("Movie title: ").strip()
                genres_raw = input("Genres (comma-separated, e.g., Action, Sci-Fi): ")
                genres_list = [g.strip() for g in genres_raw.split(",") if g.strip()]
                showtimes_raw = input(
                    "Showtimes (e.g., 18:00,8.50,40; 21:00,11.00,30): "
                )
                showtimes_list = parse_showtimes_input(showtimes_raw)
                if showtimes_list is not None:
                    if add_movie(movies_dict, title, genres_list, showtimes_list):
                        print(f"Movie '{title}' added successfully.")

            elif choice == "2":
                genre = input("Genre to search: ").strip()
                matches = find_movies_by_genre(movies_dict, genre)
                if matches:
                    print("Matching movies:", ", ".join(matches))
                else:
                    print(f"No movies found for genre '{genre}'.")

            elif choice == "3":
                max_price = read_float("Maximum ticket price ($): ")
                if max_price is not None:
                    matches = find_movies_by_max_price(movies_dict, max_price)
                    if matches:
                        print(
                            f"Movies with showtimes <= ${max_price:.2f}: "
                            + ", ".join(matches)
                        )
                    else:
                        print(f"No movies found with tickets <= ${max_price:.2f}.")

            elif choice == "4":
                customer_name = input("New customer name: ").strip()
                register_customer(customers_dict, customer_name)

            elif choice == "5":
                customer_name = input("Customer name: ").strip()
                new_order = create_order(customer_name, customers_dict)
                if new_order is not None:
                    active_order = new_order
                    print(f"Started order for {active_order['customer']}.")

            elif choice == "6":
                if active_order is None:
                    print("Error: Start an order first (option 5).")
                    continue
                display_movies_summary(movies_dict)
                movie_title = input("Movie title: ").strip()
                showtime_idx = read_int("Showtime index (e.g., 0): ")
                num_tickets = read_int("Number of tickets: ")
                if showtime_idx is not None and num_tickets is not None:
                    if book_tickets(
                        active_order, movies_dict, movie_title, showtime_idx, num_tickets
                    ):
                        print(
                            f"Reserved {num_tickets} ticket(s) for "
                            f"{active_order['movie']} in active order."
                        )

            elif choice == "7":
                if active_order is None:
                    print("Error: Start an order first (option 5).")
                    continue
                display_snack_menu(snack_menu_dict)
                item_name = input("Snack name: ").strip()
                quantity = read_int("Quantity: ")
                if quantity is not None:
                    if add_snack_to_order(
                        active_order, snack_menu_dict, item_name, quantity
                    ):
                        print(f"Added {quantity} x {item_name} to active order.")

            elif choice == "8":
                if active_order is None:
                    print("Error: No active order to check out.")
                    continue
                if not active_order.get("movie") or active_order.get("tickets", 0) <= 0:
                    print(
                        "Error: Cannot check out an order with no movie/tickets selected."
                    )
                    continue
                receipt = checkout_order(
                    active_order, movies_dict, customers_dict, fee_rates
                )
                if receipt is not None:
                    active_order = None

            elif choice == "9":
                customer_name = input("Customer name: ").strip()
                view_customer_history(customers_dict, customer_name)

            elif choice == "10":
                generate_popularity_report(movies_dict)

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Error: Invalid menu option. Please choose 0-10.")

        except Exception as exc:
            print(f"Unexpected error handled safely: {exc}")

if __name__ == "__main__":
    try:
        run_console_menu()
    except KeyboardInterrupt:
        print("\nProgram interrupted. Goodbye!")

 



