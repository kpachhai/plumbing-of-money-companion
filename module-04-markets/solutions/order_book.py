"""Lesson 11: the order book - how a price forms out of intentions."""

# (side, limit price, quantity) in the order they arrived. Arrival order is
# half the priority rule, so the list order is part of the data.
LIMIT_ORDERS = [
    ("buy",   99.0, 50),
    ("buy",  100.0, 30),
    ("buy",  100.0, 20),
    ("buy",   98.0, 40),
    ("sell", 101.0, 25),
    ("sell", 102.0, 60),
    ("sell", 101.0, 35),
]

def build_book(orders: list) -> dict:
    """Rest every limit order, best price first, earlier order first."""
    book = {"bids": [], "asks": []}
    for sequence, (side, price, quantity) in enumerate(orders):
        entry = {"price": price, "quantity": quantity, "sequence": sequence}
        book["bids" if side == "buy" else "asks"].append(entry)
    book["bids"].sort(key=lambda o: (-o["price"], o["sequence"]))
    book["asks"].sort(key=lambda o: (o["price"], o["sequence"]))
    return book

def match_market_order(book: dict, side: str, quantity: int) -> list:
    """Sweep the resting side until filled. Returns the trades made."""
    resting = book["asks"] if side == "buy" else book["bids"]
    trades = []
    while quantity > 0 and resting:
        top = resting[0]
        take = min(top["quantity"], quantity)
        trades.append((top["price"], take))
        top["quantity"] -= take
        quantity -= take
        if top["quantity"] == 0:
            resting.pop(0)
    return trades

if __name__ == "__main__":
    book = build_book(LIMIT_ORDERS)
    assert book["bids"][0]["price"] == 100.0 and book["bids"][0]["sequence"] == 1, \
        "best bid first, and the earlier of the two 100s ahead of the later"
    assert book["asks"][0]["sequence"] == 4, "cheapest ask, earliest first"

    buys = match_market_order(book, "buy", 50)
    assert buys == [(101.0, 25), (101.0, 25)], buys
    assert book["asks"][0]["quantity"] == 10, "the later 101 is partly filled"

    sells = match_market_order(book, "sell", 60)
    assert sells == [(100.0, 30), (100.0, 20), (99.0, 10)], sells

    print("market buy 50 :", " ".join(f"{q}@{p:.2f}" for p, q in buys))
    print("market sell 60:", " ".join(f"{q}@{p:.2f}" for p, q in sells))
    print(f"best bid {book['bids'][0]['price']:.2f} / best ask {book['asks'][0]['price']:.2f}")
    print("no auctioneer decided anything: the price is wherever the two "
          "sides of the book happen to meet, order by order")
