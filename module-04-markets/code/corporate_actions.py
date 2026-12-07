"""Lesson 4: corporate actions - when things happen TO your shares."""

CHAIN = {
    "registrar": {"CSD nominee": 1000},
    "csd": {"Broker A": 400, "Broker B": 600},
    "brokers": {
        "Broker A": {"alice": 160, "amir": 240},
        "Broker B": {"bob": 390, "bea": 210},
    },
}
PRICE = 20.0
DIVIDEND_PER_SHARE = 0.5

def apply_split(chain: dict, factor: int) -> None:
    """A `factor`-for-one split: every count multiplies, at every level."""
    # TODO(you): multiply EVERY count by `factor`: the registrar's block, each
    # broker's holding at the depository, and each customer's entitlement.
    # Unlike a trade, a corporate action moves all three levels at once -
    # it happens to the shares themselves, not between owners.
    raise NotImplementedError

def dividend_cascade(chain: dict, per_share: float) -> dict:
    """Cash owed to each end customer, computed from the bottom level."""
    return {
        holder: round(count * per_share, 2)
        for book in chain["brokers"].values()
        for holder, count in book.items()
    }

if __name__ == "__main__":
    value_before = CHAIN["registrar"]["CSD nominee"] * PRICE
    apply_split(CHAIN, 2)
    price_after = PRICE / 2

    assert CHAIN["registrar"]["CSD nominee"] == 2000, "the registrar's block doubled"
    assert CHAIN["csd"] == {"Broker A": 800, "Broker B": 1200}
    assert CHAIN["brokers"]["Broker A"]["alice"] == 320
    assert CHAIN["registrar"]["CSD nominee"] * price_after == value_before, \
        "a split cuts the cake differently; it does not bake more cake"

    cash = dividend_cascade(CHAIN, DIVIDEND_PER_SHARE)
    assert round(sum(cash.values()), 2) == 1000.0, \
        "the dividend totals the whole block, paid through the chain"
    assert cash["alice"] == 160.0

    print(f"after the 2-for-1 split: {CHAIN['csd']}, price {PRICE:.2f} -> {price_after:.2f}")
    for holder, amount in sorted(cash.items()):
        print(f"  {holder:6s} receives {amount:>8.2f}")
    print("a split changed every number and nobody's wealth; the dividend "
          "reached you through the chain, not from the company directly")
