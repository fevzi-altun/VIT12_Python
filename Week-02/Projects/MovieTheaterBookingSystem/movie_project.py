from functools import reduce

# --- STAGE 1: DATA STRUCTURES ---
FEE_RATES = (0.05, 0.02, 0.01)  # 5% service, 2% booking, 1% city tax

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
    """Add a new movie to the system with unique genres and showtimes."""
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

    validated_showtimes = []
    for item in showtimes_list:
        if len(item) != 3:
            print("Error: Each showtime must have (start_time, price, seats).")
            return False
        start_time, price, seats = item
        if not str(start_time).strip() or price < 0 or seats < 0:
            print("Error: Invalid showtime values.")
            return False
        validated_showtimes.append((str(start_time).strip(), float(price), int(seats)))

    if not validated_showtimes:
        print("Error: At least one showtime is required.")
        return False

    movies_dict[clean_title] = {
        "genres": unique_genres,
        "showtimes": validated_showtimes,
        "tickets_sold": 0,
    }
    return True


def display_movies_summary(movies_dict):
    """Display all movies, genres, showtimes, available seats, and tickets sold."""
    if not movies_dict:
        print("No movies currently showing.")
        return

    print("\n--- CURRENTLY SHOWING MOVIES ---")
    for title, info in movies_dict.items():
        genres_str = ", ".join(sorted(info.get("genres", set())))
        tickets_sold = info.get("tickets_sold", 0)
        print(f"\nMovie: {title} | Genres: {genres_str} | Tickets Sold: {tickets_sold}")
        for idx, (start_time, price, seats_left) in enumerate(info.get("showtimes", [])):
            print(
                f"  [{idx}] {start_time} - ${price:.2f} "
                f"(Available seats: {seats_left})"
            )


def display_snack_menu(snack_menu_dict):
    """Display available snack bar items and prices."""
    if not snack_menu_dict:
        print("Snack bar menu is currently empty.")
        return

    print("\n--- SNACK BAR MENU ---")
    for item_name, price in snack_menu_dict.items():
        print(f"  - {item_name}: ${price:.2f}")


# --- STAGE 2: FINDING MOVIES ---
def find_movies_by_genre(movies_dict, genre):
    """Return movie titles matching the given genre (case-insensitive)."""
    target = genre.strip().lower()
    if not target:
        return []

    matching_items = filter(
        lambda item: any(g.lower() == target for g in item[1]["genres"]),
        movies_dict.items(),
    )
    return list(map(lambda item: item[0], matching_items))


def find_movies_by_max_price(movies_dict, max_price):
    """Return movie titles with at least one showtime <= max_price."""
    if max_price < 0:
        return []

    matching_items = filter(
        lambda item: any(showtime[1] <= max_price for showtime in item[1]["showtimes"]),
        movies_dict.items(),
    )
    return list(map(lambda item: item[0], matching_items))


# --- STAGE 3: CUSTOMERS, BOOKING & SNACKS ---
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


def create_order(customer_name, customers_dict):
    """Initialize a new order for an existing customer."""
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
    """Select movie/showtime and reserve ticket count in the draft order."""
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
    """Add a snack bar item and quantity to the draft order."""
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


# --- STAGE 4: SUBTOTALS, RECURSIVE FEES & CHECKOUT ---
def calculate_subtotals(order, movies_dict):
    """Compute ticket subtotal, snack subtotal, combined subtotal, and unit ticket price."""
    movie_title = order["movie"]
    showtime_idx = order["showtime_idx"]
    tickets = order["tickets"]

    start_time, ticket_unit_price, _seats_left = movies_dict[movie_title]["showtimes"][
        showtime_idx
    ]
    ticket_subtotal = round(tickets * ticket_unit_price, 2)

    snack_subtotal = round(
        reduce(
            lambda acc, item: acc + (item[1] * item[2]),
            order.get("snacks", []),
            0.0,
        ),
        2,
    )
    subtotal = round(ticket_subtotal + snack_subtotal, 2)

    return {
        "start_time": start_time,
        "ticket_unit_price": ticket_unit_price,
        "ticket_subtotal": ticket_subtotal,
        "snack_subtotal": snack_subtotal,
        "subtotal": subtotal,
    }


def apply_fees_recursive(amount, rates, idx=0):
    """
    Recursively apply sequential percentage fees to the running total.
    Returns (final_total_float, fee_breakdown_list).
    """
    if idx >= len(rates):
        return round(float(amount), 2), []

    rate = rates[idx]
    fee_amount = round(amount * rate, 2)
    next_amount = round(amount + fee_amount, 2)
    final_total, rest = apply_fees_recursive(next_amount, rates, idx + 1)
    return final_total, [(rate, fee_amount)] + rest


def print_receipt(order, subtotals, fee_breakdown, total_due):
    """Print an itemized receipt for a completed order."""
    print("\n" + "=" * 48)
    print("CINEMA & SNACK BAR RECEIPT")
    print("=" * 48)
    print(f"Customer:       {order['customer']}")
    print(f"Movie:          {order['movie']} ({subtotals['start_time']})")
    print(
        f"Tickets:        {order['tickets']} x ${subtotals['ticket_unit_price']:.2f}"
        f"{'':10}${subtotals['ticket_subtotal']:7.2f}"
    )
    for item_name, qty, unit_price in order.get("snacks", []):
        line_total = qty * unit_price
        label = f"{item_name} (x{qty})"
        print(f"{label:32}${unit_price:6.2f}  ${line_total:7.2f}")

    print("-" * 48)
    print(f"{'Subtotal':32}${'':8}${subtotals['subtotal']:7.2f}")
    for rate, fee_amount in fee_breakdown:
        pct_label = f"Fee ({rate * 100:.0f}%)"
        print(f"{pct_label:32}${'':8}${fee_amount:7.2f}")
    print(f"{'TOTAL DUE':32}${'':8}${total_due:7.2f}")
    print("=" * 48)


def checkout_order(order, movies_dict, customers_dict, fee_rates=FEE_RATES):
    """
    Finalize an order: verify seat availability, compute totals and fees,
    print receipt, update showtime seats & tickets_sold, and record history.
    """
    movie_title = order.get("movie")
    showtime_idx = order.get("showtime_idx")
    tickets_count = order.get("tickets", 0)
    customer_name = order.get("customer")

    if not movie_title or showtime_idx is None or tickets_count <= 0:
        print("Error: Order has no valid movie or ticket selection.")
        return None

    if customer_name not in customers_dict:
        print(f"Error: Customer '{customer_name}' not found.")
        return None

    showtimes = movies_dict[movie_title]["showtimes"]
    start_time, price, seats_left = showtimes[showtime_idx]
    if tickets_count > seats_left:
        print(
            f"Error: Insufficient seats at checkout ({seats_left} left, {tickets_count} requested)."
        )
        return None

    subtotals = calculate_subtotals(order, movies_dict)
    total_due, fee_breakdown = apply_fees_recursive(subtotals["subtotal"], fee_rates)
    total_due = round(total_due, 2)
    # Commit inventory and customer history changes
    showtimes[showtime_idx] = (start_time, price, seats_left - tickets_count)
    movies_dict[movie_title]["tickets_sold"] += tickets_count

    completed_record = {
        "movie": movie_title,
        "showtime": start_time,
        "tickets": tickets_count,
        "snacks": list(order.get("snacks", [])),
        "subtotal": subtotals["subtotal"],
        "fees": fee_breakdown,
        "total": total_due,
    }
    customers_dict[customer_name].append(completed_record)

    print_receipt(order, subtotals, fee_breakdown, total_due)
    return completed_record


# --- STAGE 5: CUSTOMER HISTORY & POPULARITY REPORT ---
def view_customer_history(customers_dict, customer_name):
    """Display past orders for the specified customer."""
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
    """Sort movies by total tickets sold in descending order and print report."""
    ranked_movies = sorted(
        movies_dict.items(),
        key=lambda item: item[1].get("tickets_sold", 0),
        reverse=True,
    )

    print("\n--- Movie Popularity Report (by Tickets Sold) ---")
    for rank, (title, info) in enumerate(ranked_movies, start=1):
        tickets_sold = info.get("tickets_sold", 0)
        print(f"{rank}. {title}: {tickets_sold} ticket(s) sold")

    return ranked_movies


# --- CONSOLE INPUT & GUIDED ORDER TRANSACTION ---
def read_int(prompt):
    """Safely read an integer from console input."""
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        print("Error: Please enter a valid whole number.")
        return None


def read_float(prompt):
    """Safely read a float from console input."""
    raw = input(prompt).strip()
    try:
        return float(raw)
    except ValueError:
        print("Error: Please enter a valid number.")
        return None


def parse_showtimes_input(raw_text):
    """
    Parse showtimes in format 'HH:MM,price,seats; HH:MM,price,seats'.
    Returns a list of (str, float, int) tuples or None on error.
    """
    parts = [chunk.strip() for chunk in raw_text.split(";") if chunk.strip()]
    if not parts:
        print("Error: Please provide at least one showtime.")
        return None

    parsed = []
    for chunk in parts:
        fields = [f.strip() for f in chunk.split(",")]
        if len(fields) != 3:
            print(
                f"Error: Invalid showtime '{chunk}'. Use format HH:MM,price,seats."
            )
            return None
        start_time, price_str, seats_str = fields
        try:
            price = float(price_str)
            seats = int(seats_str)
        except ValueError:
            print(f"Error: Non-numeric price or seats in '{chunk}'.")
            return None
        parsed.append((start_time, price, seats))

    return parsed


def prompt_yes_no(prompt):
    """Ask a yes/no question and return True for yes, False for no."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes", "e", "evet"):
            return True
        if answer in ("n", "no", "h", "hayir", "hayır"):
            return False
        print("Error: Please enter 'y' (yes) or 'n' (no).")


def rollback_order_snapshot(
    movies_dict,
    customers_dict,
    customer_name,
    movie_title,
    showtime_idx,
    snapshot,
):
    """Restore pre-checkout state if committing an order fails."""
    if movie_title and showtime_idx is not None:
        movies_dict[movie_title]["showtimes"][showtime_idx] = snapshot["showtime"]
        movies_dict[movie_title]["tickets_sold"] = snapshot["tickets_sold"]

    if not snapshot["had_customer"]:
        customers_dict.pop(customer_name, None)
    else:
        del customers_dict[customer_name][snapshot["prev_orders_len"] :]


def process_guided_order(movies_dict, snack_menu_dict, customers_dict, fee_rates):
    """
    Guide staff through a complete order transaction (customer -> movie/tickets ->
    optional snacks -> payment confirmation) before committing changes, with
    rollback if cancelled or if an error occurs mid-commit.
    """
    print("\n--- NEW ORDER TRANSACTION ---")

    # 1. Customer step
    customer_name = input("Customer name (or 'cancel' to abort): ").strip()
    if not customer_name or customer_name.lower() == "cancel":
        print("Order cancelled. Returning to main menu.")
        return

    matched_customer = next(
        (name for name in customers_dict if name.lower() == customer_name.lower()),
        None,
    )
    is_new_customer = False
    if matched_customer is None:
        if prompt_yes_no(
            f"Customer '{customer_name}' not found. Register as new customer? (y/n): "
        ):
            matched_customer = customer_name
            is_new_customer = True
        else:
            print("Order cancelled. Returning to main menu.")
            return

    draft_order = {
        "customer": matched_customer,
        "movie": None,
        "showtime_idx": None,
        "tickets": 0,
        "snacks": [],
    }

    # 2. Movie & ticket selection step
    while True:
        display_movies_summary(movies_dict)
        movie_title = input("Select movie title (or 'cancel' to abort): ").strip()
        if movie_title.lower() == "cancel":
            print("Order cancelled (rolled back). No changes saved.")
            return

        showtime_idx = read_int("Showtime index (e.g., 0): ")
        num_tickets = read_int("Number of tickets: ")
        if showtime_idx is None or num_tickets is None:
            continue

        if book_tickets(
            draft_order, movies_dict, movie_title, showtime_idx, num_tickets
        ):
            print(
                f"Selected {num_tickets} ticket(s) for '{draft_order['movie']}'."
            )
            break

    # 3. Optional snack bar loop
    while prompt_yes_no("Would you like to add a snack? (y/n): "):
        display_snack_menu(snack_menu_dict)
        item_name = input("Snack name: ").strip()
        quantity = read_int("Quantity: ")
        if quantity is not None:
            if add_snack_to_order(draft_order, snack_menu_dict, item_name, quantity):
                print(f"Added {quantity} x {item_name}.")

    # 4. Payment confirmation -> Commit or Rollback
    if not prompt_yes_no("Complete payment and finalize order? (y/n): "):
        print("Payment not completed. Order rolled back — no records written.")
        return

    selected_movie = draft_order["movie"]
    selected_idx = draft_order["showtime_idx"]
    snapshot = {
        "showtime": movies_dict[selected_movie]["showtimes"][selected_idx],
        "tickets_sold": movies_dict[selected_movie]["tickets_sold"],
        "had_customer": matched_customer in customers_dict,
        "prev_orders_len": len(customers_dict.get(matched_customer, [])),
    }

    try:
        if is_new_customer:
            customers_dict[matched_customer] = []

        receipt = checkout_order(
            draft_order, movies_dict, customers_dict, fee_rates
        )
        if receipt is None:
            raise RuntimeError("Checkout failed.")
        print("Order completed and saved successfully!")
    except Exception as exc:
        rollback_order_snapshot(
            movies_dict,
            customers_dict,
            matched_customer,
            selected_movie,
            selected_idx,
            snapshot,
        )
        print(f"Transaction rolled back due to error: {exc}")


def run_console_menu(
    movies_dict=movies,
    snack_menu_dict=snack_menu,
    customers_dict=customers,
    fee_rates=FEE_RATES,
):
    """Run the interactive front-desk console menu."""
    while True:
        print("\n" + "=" * 48)
        print("DOWNTOWN CINEMA - FRONT DESK SYSTEM")
        print("=" * 48)
        print("1. Add Movie")
        print("2. Find Movies by Genre")
        print("3. Find Movies by Max Price")
        print("4. View All Movies & Showtimes")
        print("5. View Snack Bar Menu")
        print("6. New Order (Guided Checkout)")
        print("7. View Customer History")
        print("8. Popularity Report")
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
                display_movies_summary(movies_dict)

            elif choice == "5":
                display_snack_menu(snack_menu_dict)

            elif choice == "6":
                process_guided_order(
                    movies_dict, snack_menu_dict, customers_dict, fee_rates
                )

            elif choice == "7":
                customer_name = input("Customer name: ").strip()
                view_customer_history(customers_dict, customer_name)

            elif choice == "8":
                generate_popularity_report(movies_dict)

            elif choice == "0":
                print("Goodbye!")
                break

            else:
                print("Error: Invalid menu option. Please choose 0-8.")

        except Exception as exc:
            print(f"Unexpected error handled safely: {exc}")


if __name__ == "__main__":
    try:
        run_console_menu()
    except KeyboardInterrupt:
        print("\nSession interrupted. Goodbye!")