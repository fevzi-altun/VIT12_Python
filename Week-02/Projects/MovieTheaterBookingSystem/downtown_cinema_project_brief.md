# Project Brief: Movie Theater Booking System

* **Client:** Downtown Cinema
* **Requested by:** Theater Manager
* **Project Type:** In-house console application (no internet, no saved files — runs fresh each time for now)

---

## Background

We run a small movie theater and currently track everything on paper — which movies are playing, how many seats are booked, and what customers order from the snack bar. It's slow and error-prone. We'd like a simple program our staff can run at the front desk to manage all of this on the computer instead.

We don't need anything fancy — no graphics, no website. A simple program you type commands into is perfectly fine. We just need it to be reliable and easy to use.

---

## What We Need

### 1. Managing Movies
Staff should be able to add a new movie to what's currently showing. For each movie we need to record its title, what genres it belongs to (a movie can belong to more than one genre, but never the same genre twice), and its showtimes. Each showtime needs a start time, a ticket price, and how many seats the auditorium has for that showing.

### 2. Finding a Movie
Customers often ask things like *"what comedies are playing?"* or *"what's showing for under $9?"* Staff should be able to look up movies by genre, or by a maximum ticket price, and get back a list of matching movies.

### 3. Booking Tickets
When a customer wants tickets, staff should be able to select the movie, pick one of its showtimes, and enter how many seats the customer wants. Obviously, we can't sell more seats than the auditorium has left for that showing — the system needs to catch this and refuse the booking if there aren't enough seats.

### 4. Snack Bar Orders
Before checking out, customers often want popcorn, drinks, and other snacks. Staff should be able to add snack bar items (with a quantity) to the customer's current order, from a menu the theater maintains.

### 5. Checking Out
When the customer is ready to pay, the system should:
* Add up the cost of their tickets.
* Add up the cost of everything from the snack bar.
* Apply our required fees on top of the total (see **Fee Policy** below).
* Print a clear, itemized receipt.
* Update the seat count for that showing, and record that this movie sold more tickets (we want to know our most popular movies).
* Save this order into that customer's history, so we can look it up later if they have a question.

### 6. Customer History
Staff should be able to pull up a customer and see every order they've placed in the past.

### 7. Popularity Report
Management wants a report, on demand, showing our top-selling movies, ranked by number of tickets sold.

---

## Fee Policy (Important — Please Read Carefully)

Every order is subject to three separate fees, applied one after another, in this exact order:

1. A **5% service fee**, applied to the order subtotal.
2. A **2% booking fee**, applied to the amount after the service fee has already been added.
3. A **1% city tax**, applied to the amount after both previous fees have already been added.

In other words, each fee is calculated on top of the running total so far — not all three calculated separately on the original subtotal and added at once. This is how our accountant requires it to be calculated, and it needs to be exactly right, since it affects our tax filings.

> **Hint for the curious:** This kind of *"apply one step, then repeat the same process on what's left"* calculation is naturally suited to a specific technique you've learned recently in class — think about which one before you start coding.

---

## Sample Receipt (What the Output Should Look Like)

```text
========== RECEIPT ==========
Customer: Ahmet Yılmaz
Movie:    Galaxy Quest 2 (19:30)
------------------------------
Tickets (2 x $10.00)   $20.00
Popcorn (Large) x1      $6.00
Cola x2                  $7.00
------------------------------
Subtotal:               $33.00
Total with fees:         $36.30
==============================
```

The receipt should be neatly aligned in columns, not just a plain list of numbers — our customers should be able to read it at a glance.

---

## Things That Must Not Happen

Our staff are not always careful, so please make sure the program doesn't crash or show a confusing error in these situations:

* Someone tries to book more seats than are actually available.
* Someone tries to check out an order that has no movie selected yet.
* Someone enters a customer or movie that doesn't exist in the system.
* Someone searches for a genre we don't currently have any movies in — this should just show `"no results"`, not break the program.

Instead, the program should show a short, clear message explaining what went wrong.

---

## What We Don't Need (Yet)

* **No file saving or loading** — it's fine if all the data disappears when the program closes. We know this is a limitation and we're okay with it for now; a future version may add this.
* **No graphical interface** — a text-based menu is completely fine.
* **No online payments** — assume payment is handled separately at the register.

---

## Technical Constraints from Your Instructor

*(These aren't from the client — they're course requirements for this assignment.)*

To make sure you're practicing everything from Weeks 1 and 2, your solution must include, at minimum:

* **Dictionaries, lists, tuples, and sets** — each used somewhere they genuinely make sense (think about why each data structure fits the piece of data it's holding).
* **At least 12 separate functions**, each with a single clear responsibility.
* **One recursive function** (see the hint in the Fee Policy section above).
* **At least one use each** of `lambda`, `map()`, `filter()`, and `reduce()`.
* **No file reading or writing** anywhere in your code.

How you design your data structures and functions is entirely up to you — the client only cares that the program behaves correctly and doesn't crash.

---

## Suggested Grading Rubric

| Criteria | Points |
| :--- | :---: |
| All required client features work correctly | 30 |
| Sensible use of dictionaries, lists, tuples, and sets | 15 |
| Well-organized functions, each with a clear purpose | 15 |
| Working recursive fee calculation | 15 |
| Correct use of `map`, `filter`, `reduce`, and `lambda` | 15 |
| Handles all four "must not happen" cases gracefully | 10 |
| **Total** | **100** |