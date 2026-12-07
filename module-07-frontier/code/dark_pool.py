"""Lesson 6: lit books, dark pools, and the cost of being seen."""

# A lit book: price levels and the size resting at each, cheapest first.
BOOK = [(100.00, 2_000), (100.05, 3_000), (100.15, 5_000),
        (100.40, 8_000), (100.90, 15_000), (102.00, 40_000)]
ARRIVAL = 100.00          # the mid when the decision to trade was made
ORDER = 30_000

def walk_the_book(size: int, book: list = BOOK) -> float:
    """Consume the book from the top and return the average price paid."""
    remaining, cost = size, 0.0
    for price, available in book:
        take = min(remaining, available)
        cost += take * price
        remaining -= take
        if remaining == 0:
            break
    if remaining:
        raise ValueError("the book is not deep enough for this order")
    return cost / size

def cross_in_dark(size: int, mid: float = ARRIVAL, delay_cost: float = 0.0008) -> float:
    """A dark pool crosses at the mid, if a counterparty turns up.

    The price is better and the fill is not guaranteed; waiting for one has
    its own cost, charged here as a fraction of the mid.
    """
    return mid * (1 + delay_cost)

def shortfall(executed: float, size: int, arrival: float = ARRIVAL) -> float:
    """Implementation shortfall: what the decision cost against the paper price."""
    # TODO(you): the shortfall is what the order paid above the price that was
    # on the screen when somebody decided to trade, times the size.
    raise NotImplementedError

if __name__ == "__main__":
    lit = walk_the_book(ORDER)
    dark = cross_in_dark(ORDER)
    lit_cost, dark_cost = shortfall(lit, ORDER), shortfall(dark, ORDER)

    small = walk_the_book(2_000)
    assert abs(shortfall(small, 2_000)) < 1e-9, \
        "a small order fills at the top of the book and costs nothing extra"
    assert lit > dark, "at this size the book is dearer than the mid"
    assert lit_cost > dark_cost > 0, "both cost something; the lit book costs more"

    print(f"order of {ORDER:,} against a mid of {ARRIVAL:.2f}")
    print(f"  walking the lit book: {lit:.4f}, shortfall {lit_cost:,.0f}")
    print(f"  crossed in the dark:  {dark:.4f}, shortfall {dark_cost:,.0f}")
    print(f"  a 2,000 order on the same book pays {small:.4f}, no shortfall at all")
    print("size is the whole story: the same venue that is free for a small order "
          "charges a large one for the information it gave away")
