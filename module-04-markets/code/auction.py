"""Lesson 10: primary issuance - where a security is born, and at what price."""

ON_OFFER = 1000
# (bidder, price willing to pay per 100 face, quantity wanted)
BIDS = [
    ("pension fund",  99.80, 400),
    ("bank treasury", 99.95, 300),
    ("dealer desk",    99.60, 500),
    ("insurer",       99.90, 350),
    ("retail book",   99.50, 250),
]

def allocate(bids: list, on_offer: int) -> tuple:
    """Fill the best bids first; everyone pays the last price that filled."""
    # TODO(you): sort the bids from the highest price down, fill each in turn
    # until `on_offer` is exhausted (the last one filled may be partial),
    # and return ({bidder: quantity filled}, the price of that last fill).
    # A uniform-price auction charges everybody the marginal price, not
    # what they each bid.
    raise NotImplementedError

if __name__ == "__main__":
    fills, clearing = allocate(BIDS, ON_OFFER)
    assert sum(fills.values()) == ON_OFFER, "the whole issue is sold"
    assert clearing == 99.80, clearing
    assert fills["bank treasury"] == 300 and fills["insurer"] == 350
    assert fills["pension fund"] == 350, "the marginal bidder is filled partially"
    assert "dealer desk" not in fills and "retail book" not in fills, \
        "bids below the clearing price get nothing"
    for bidder, quantity in fills.items():
        bid_price = next(p for b, p, _ in BIDS if b == bidder)
        assert bid_price >= clearing, "nobody filled below the clearing price"

    proceeds = ON_OFFER * clearing / 100
    for bidder, price, wanted in sorted(BIDS, key=lambda b: -b[1]):
        got = fills.get(bidder, 0)
        print(f"{bidder:14s} bid {price:>6.2f} for {wanted:>4}  -> filled {got:>4}")
    print(f"clearing price {clearing:.2f}, proceeds {proceeds:.2f}: everyone who "
          f"filled pays the same price, including the ones who bid more")
