"""Lesson 5: request for quote, when the size is too big for the pool."""

POOL_CASH, POOL_BONDS = 100_000_000.0, 1_000_000.0     # spot 100.00
SIZE = 50_000_000.0                                     # half the pool

# Five makers, each with an inventory-driven skew over the 100.00 mid.
MAKERS = [("maker-a", 0.0012, True), ("maker-b", 0.0035, True),
          ("maker-c", 0.0008, False), ("maker-d", 0.0021, True),
          ("maker-e", 0.0016, True)]

def pool_price(cash_in: float) -> float:
    """What the constant-product pool charges for this size."""
    k = POOL_CASH * POOL_BONDS
    bonds_out = POOL_BONDS - k / (POOL_CASH + cash_in)
    return cash_in / bonds_out

def quotes(mid: float = 100.0) -> list:
    """Each vetted maker returns a price, or declines."""
    return [(name, mid * (1 + skew)) for name, skew, willing in MAKERS if willing]

def best_quote(mid: float = 100.0) -> tuple:
    """Run the auction: the buyer takes the lowest offer."""
    # TODO(you): collect the quotes and return the (name, price) pair with the
    # lowest price. The buyer is buying, so lowest wins.
    raise NotImplementedError

if __name__ == "__main__":
    pool = pool_price(SIZE)
    name, quoted = best_quote()
    assert len(quotes()) == 4, "one maker declined to quote, which is allowed"
    assert quoted < pool, "for this size the auction must beat the formula"

    saving = (pool - quoted) * SIZE / pool
    print(f"pool price for {SIZE:,.0f}: {pool:.2f} ({pool / 100 - 1:.2%} over mid)")
    print(f"best of {len(quotes())} quotes: {quoted:.2f} from {name} "
          f"({quoted / 100 - 1:.2%} over mid)")
    print(f"difference on this trade: {saving:,.0f}")
    assert saving > 10_000_000, "the difference at this size is not a rounding error"
    assert best_quote()[0] == "maker-a", "the auction takes the best price actually shown"
    keenest = min(MAKERS, key=lambda m: m[1])
    assert keenest[0] == "maker-c" and not keenest[2], \
        "the finest price in the room belongs to the maker who did not quote"
    print(f"the keenest maker in the room, {keenest[0]}, declined to quote at all")
    print("the pool quotes everybody the same formula and charges you for your own size; "
          "the auction asks five firms, and you get the best price somebody chose to show")
