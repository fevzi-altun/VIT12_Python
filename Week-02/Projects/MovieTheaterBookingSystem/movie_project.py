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
    

    print("\n--- Movie Popularity Report (by Tickets Sold) ---")
    for rank, (title, info) in enumerate(ranked_movies, start=1):
        tickets_sold = info.get("tickets_sold", 0)
        print(f"{rank}. {title}: {tickets_sold} ticket(s) sold")

    return ranked_movies



