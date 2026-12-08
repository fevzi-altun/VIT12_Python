import pprint

from movie_project import (
    FEE_RATES,
    add_movie,
    add_snack_to_order,
    apply_fees_recursive,
    book_tickets,
    calculate_subtotals,
    checkout_order,
    create_order,
    customers,
    find_movies_by_genre,
    find_movies_by_max_price,
    generate_popularity_report,
    movies,
    snack_menu,
    view_customer_history,
)
print("DOSYA YUKLENDI")

def print_all_objects(fee_rates, menu, movies_dict, customers_dict, active_order):
    """Print the contents of all main data structures during testing."""
    line_width = 56
    print("\n" + "=" * line_width)
    print(f"{'CURRENT STATE OF ALL OBJECTS':^{line_width}}")
    print("=" * line_width)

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
    print("=" * line_width + "\n")


def run_stage_1_tests():
    """Test initial data structures and add_movie."""
    print("Running Stage 1 tests...")

    # Duplicate genre should be deduplicated by the set
    assert add_movie(
        movies,
        "Starlight Express",
        ["Action", "Adventure", "Action"],
        [("17:00", 8.50, 40), ("20:15", 11.00, 35)],
    ) is True
    assert movies["Starlight Express"]["genres"] == {"Action", "Adventure"}
    assert movies["Starlight Express"]["tickets_sold"] == 0

    # Adding an already existing movie should fail cleanly
    assert add_movie(
        movies,
        "Starlight Express",
        ["Drama"],
        [("15:00", 7.00, 20)],
    ) is False

    print("Stage 1 tests passed.")


def run_stage_2_tests():
    """Test genre and max-price search functions."""
    print("Running Stage 2 tests...")

    comedy_matches = find_movies_by_genre(movies, "comedy")
    assert comedy_matches == ["Galaxy Quest 2"]

    assert find_movies_by_genre(movies, "Horror") == []

    budget_matches = find_movies_by_max_price(movies, 9.00)
    assert budget_matches == ["Starlight Express"]

    all_under_12 = find_movies_by_max_price(movies, 12.00)
    assert set(all_under_12) == {"Galaxy Quest 2", "Starlight Express"}

    print("Stage 2 tests passed.")


def run_stage_3_tests():
    """Test order creation, ticket booking, and snack bar additions."""
    print("Running Stage 3 tests...")

    # Unknown customer returns None
    assert create_order("Unknown Person", customers) is None

    # Case-insensitive customer lookup resolves to canonical name
    order = create_order("ahmet yılmaz", customers)
    assert order is not None
    assert order["customer"] == "Ahmet Yılmaz"

    # Overbooking should be rejected
    assert book_tickets(order, movies, "Galaxy Quest 2", 0, 999) is False
    assert order["tickets"] == 0

    # Invalid snack should be rejected
    assert add_snack_to_order(order, snack_menu, "Ice Cream", 1) is False

    # Valid ticket and snack additions
    assert book_tickets(order, movies, "Galaxy Quest 2", 0, 2) is True
    assert add_snack_to_order(order, snack_menu, "Popcorn (Large)", 1) is True
    assert add_snack_to_order(order, snack_menu, "Cola", 2) is True

    print("Stage 3 tests passed.")
    return order


def run_stage_4_tests(order):
    """Test subtotals, recursive fees, checkout updates, and receipt output."""
    print("Running Stage 4 tests...")

    # Expected subtotals:
    # 2 tickets * $10.00 = $20.00
    # 1 Popcorn * $6.00 + 2 Cola * $3.50 ($7.00) = $13.00
    # Subtotal = $33.00
    subtotals = calculate_subtotals(order, movies)
    assert subtotals["ticket_subtotal"] == 20.00
    assert subtotals["snack_subtotal"] == 13.00
    assert subtotals["subtotal"] == 33.00

    # Recursive fee check:
    # 33.00 * 1.05 = 34.65
    # 34.65 * 1.02 = 35.343
    # 35.343 * 1.01 = 35.69643
    final_total, breakdown = apply_fees_recursive(subtotals["subtotal"], FEE_RATES)
    assert len(breakdown) == 3
    assert round(final_total, 2) == 35.70

    initial_seats = movies["Galaxy Quest 2"]["showtimes"][0][2]
    initial_sold = movies["Galaxy Quest 2"]["tickets_sold"]

    receipt = checkout_order(order, movies, customers, FEE_RATES)
    assert receipt is not None
    assert receipt["total"] == 35.70
    assert len(customers["Ahmet Yılmaz"]) == 1
    assert movies["Galaxy Quest 2"]["showtimes"][0][2] == initial_seats - 2
    assert movies["Galaxy Quest 2"]["tickets_sold"] == initial_sold + 2

    print("Stage 4 tests passed.")

def run_stage_5_tests():
    """Test customer order history and movie popularity report."""
    print("Running Stage 5 tests...")

    # Unknown customer & customer with empty history
    assert view_customer_history(customers, "No Such Customer") is False
    customers["Zeynep Kaya"] = []
    assert view_customer_history(customers, "Zeynep Kaya") is True

    # Case-insensitive lookup for customer with a completed order
    assert view_customer_history(customers, "ahmet yılmaz") is True

    # Popularity report: Galaxy Quest 2 has 2 sold, Starlight Express has 0
    ranked = generate_popularity_report(movies)
    print(f"ranked : {ranked}")
    ranked_titles = [title for title, _info in ranked]
    print(f"ranked titles : {ranked_titles}")
    assert ranked_titles[0] == "Galaxy Quest 2"
    assert ranked_titles[-1] == "Starlight Express"

    print("Stage 5 tests passed.")


if __name__ == "__main__":
    run_stage_1_tests()
    run_stage_2_tests()
    active_order = run_stage_3_tests()
    run_stage_4_tests(active_order)
    run_stage_5_tests()

    print_all_objects(FEE_RATES, snack_menu, movies, customers, active_order)
    print("ALL TESTS COMPLETED SUCCESSFULLY!")