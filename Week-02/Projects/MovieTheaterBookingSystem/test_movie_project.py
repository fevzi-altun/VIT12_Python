import copy
import pprint
from unittest.mock import patch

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
    process_guided_order,
    register_customer,
    rollback_order_snapshot,
    snack_menu,
    view_customer_history,
)


def print_all_objects(fee_rates, menu, movies_dict, customers_dict, active_order=None):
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

    if active_order is not None:
        print("\n--- active_order (dict) ---")
        pprint.pprint(active_order)

    print("=" * line_width + "\n")


def run_stage_1_tests(movies_dict):
    """Test initial data structures and add_movie."""
    print("Running Stage 1 tests...")

    assert add_movie(
        movies_dict,
        "Starlight Express",
        ["Action", "Adventure", "Action"],
        [("17:00", 8.50, 40), ("20:15", 11.00, 35)],
    ) is True
    assert movies_dict["Starlight Express"]["genres"] == {"Action", "Adventure"}
    assert movies_dict["Starlight Express"]["tickets_sold"] == 0

    # Duplicate title should fail cleanly
    assert add_movie(
        movies_dict,
        "Starlight Express",
        ["Drama"],
        [("15:00", 7.00, 20)],
    ) is False

    print("Stage 1 tests passed.")


def run_stage_2_tests(movies_dict):
    """Test genre and max-price search functions."""
    print("Running Stage 2 tests...")

    assert find_movies_by_genre(movies_dict, "comedy") == ["Galaxy Quest 2"]
    assert find_movies_by_genre(movies_dict, "Horror") == []
    assert find_movies_by_max_price(movies_dict, 9.00) == ["Starlight Express"]
    assert set(find_movies_by_max_price(movies_dict, 12.00)) == {
        "Galaxy Quest 2",
        "Starlight Express",
    }

    print("Stage 2 tests passed.")


def run_stage_3_tests(movies_dict, customers_dict, menu_dict):
    """Test customer registration, order creation, ticket booking, and snacks."""
    print("Running Stage 3 tests...")

    assert register_customer(customers_dict, "ahmet yılmaz") is False
    assert register_customer(customers_dict, "Zeynep Kaya") is True
    assert "Zeynep Kaya" in customers_dict

    assert create_order("Unknown Person", customers_dict) is None
    order = create_order("ahmet yılmaz", customers_dict)
    assert order is not None
    assert order["customer"] == "Ahmet Yılmaz"

    # Overbooking and invalid snack checks
    assert book_tickets(order, movies_dict, "Galaxy Quest 2", 0, 999) is False
    assert order["tickets"] == 0
    assert add_snack_to_order(order, menu_dict, "Ice Cream", 1) is False

    # Valid selections
    assert book_tickets(order, movies_dict, "Galaxy Quest 2", 0, 2) is True
    assert add_snack_to_order(order, menu_dict, "Popcorn (Large)", 1) is True
    assert add_snack_to_order(order, menu_dict, "Cola", 2) is True

    print("Stage 3 tests passed.")
    return order


def run_stage_4_tests(order, movies_dict, customers_dict, fee_rates):
    """Test subtotals, recursive fees, checkout updates, and receipt output."""
    print("Running Stage 4 tests...")

    subtotals = calculate_subtotals(order, movies_dict)
    assert subtotals["ticket_subtotal"] == 20.00
    assert subtotals["snack_subtotal"] == 13.00
    assert subtotals["subtotal"] == 33.00

    final_total, breakdown = apply_fees_recursive(subtotals["subtotal"], fee_rates)
    assert len(breakdown) == 3
    print("DEBUG final_total:", final_total, "breakdown:", breakdown)
    assert round(final_total, 2) == 35.69

    initial_seats = movies_dict["Galaxy Quest 2"]["showtimes"][0][2]
    initial_sold = movies_dict["Galaxy Quest 2"]["tickets_sold"]

    receipt = checkout_order(order, movies_dict, customers_dict, fee_rates)
    assert receipt is not None
    assert receipt["total"] == 35.69
    assert len(customers_dict["Ahmet Yılmaz"]) == 1
    assert movies_dict["Galaxy Quest 2"]["showtimes"][0][2] == initial_seats - 2
    assert movies_dict["Galaxy Quest 2"]["tickets_sold"] == initial_sold + 2

    print("Stage 4 tests passed.")


def run_stage_5_tests(movies_dict, customers_dict):
    """Test customer history and popularity report."""
    print("Running Stage 5 tests...")

    assert view_customer_history(customers_dict, "Unknown Person") is False
    assert view_customer_history(customers_dict, "Zeynep Kaya") is True
    assert view_customer_history(customers_dict, "ahmet yılmaz") is True

    ranked = generate_popularity_report(movies_dict)
    assert ranked[0][0] == "Galaxy Quest 2"
    assert ranked[0][1]["tickets_sold"] == 2

    print("Stage 5 tests passed.")


def run_transaction_and_rollback_tests(movies_dict, customers_dict, menu_dict, fee_rates):
    """Test rollback_order_snapshot and guided order commit/abort flows."""
    print("Running transaction & rollback tests...")

    # 1. Direct rollback_order_snapshot test
    snapshot = {
        "showtime": movies_dict["Galaxy Quest 2"]["showtimes"][0],
        "tickets_sold": movies_dict["Galaxy Quest 2"]["tickets_sold"],
        "had_customer": False,
        "prev_orders_len": 0,
    }
    customers_dict["Temp User"] = [{"total": 99.99}]
    movies_dict["Galaxy Quest 2"]["showtimes"][0] = ("19:30", 10.00, 0)
    movies_dict["Galaxy Quest 2"]["tickets_sold"] = 999

    rollback_order_snapshot(
        movies_dict, customers_dict, "Temp User", "Galaxy Quest 2", 0, snapshot
    )
    assert "Temp User" not in customers_dict
    assert movies_dict["Galaxy Quest 2"]["showtimes"][0] == snapshot["showtime"]
    assert movies_dict["Galaxy Quest 2"]["tickets_sold"] == snapshot["tickets_sold"]

    # 2. Guided order aborted at payment -> nothing persisted
    seats_before = movies_dict["Starlight Express"]["showtimes"][0][2]
    sold_before = movies_dict["Starlight Express"]["tickets_sold"]
    cancelled_inputs = iter([
        "Mert Demir",       # Customer name
        "y",                # Register as new customer?
        "Starlight Express",# Movie title
        "0",                # Showtime index
        "3",                # Tickets
        "n",                # Add snack?
        "n",                # Complete payment? -> Rollback
    ])
    with patch("builtins.input", lambda _prompt="": next(cancelled_inputs)):
        process_guided_order(movies_dict, menu_dict, customers_dict, fee_rates)

    assert "Mert Demir" not in customers_dict
    assert movies_dict["Starlight Express"]["showtimes"][0][2] == seats_before
    assert movies_dict["Starlight Express"]["tickets_sold"] == sold_before

    # 3. Guided order confirmed -> customer, seats, tickets_sold, and history committed
    completed_inputs = iter([
        "Mert Demir",       # Customer name
        "y",                # Register as new customer?
        "Starlight Express",# Movie title
        "0",                # Showtime index
        "3",                # Tickets (3 * $8.50 = $25.50)
        "y",                # Add snack?
        "Nachos",           # Snack name ($5.50)
        "1",                # Quantity
        "n",                # Add another snack?
        "y",                # Complete payment? -> Commit
    ])
    with patch("builtins.input", lambda _prompt="": next(completed_inputs)):
        process_guided_order(movies_dict, menu_dict, customers_dict, fee_rates)

    assert "Mert Demir" in customers_dict
    assert len(customers_dict["Mert Demir"]) == 1
    assert movies_dict["Starlight Express"]["showtimes"][0][2] == seats_before - 3
    assert movies_dict["Starlight Express"]["tickets_sold"] == sold_before + 3

    print("Transaction & rollback tests passed.")


if __name__ == "__main__":
    test_movies = copy.deepcopy(movies)
    test_customers = copy.deepcopy(customers)

    run_stage_1_tests(test_movies)
    run_stage_2_tests(test_movies)
    active_order = run_stage_3_tests(test_movies, test_customers, snack_menu)
    run_stage_4_tests(active_order, test_movies, test_customers, FEE_RATES)
    run_stage_5_tests(test_movies, test_customers)
    run_transaction_and_rollback_tests(test_movies, test_customers, snack_menu, FEE_RATES)

    print_all_objects(FEE_RATES, snack_menu, test_movies, test_customers, active_order)
    print("ALL TESTS COMPLETED SUCCESSFULLY!")