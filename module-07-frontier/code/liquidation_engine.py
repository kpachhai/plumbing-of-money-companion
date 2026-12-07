"""Lesson 10: the liquidation engine, and the ugly last resort."""

MAINTENANCE = 0.05          # close a position once equity falls below 5% of notional
INSURANCE_START = 2_000.0

# Eight leveraged longs: (name, contracts, entry price, margin posted)
BOOK = [("t1", 40, 100.0, 900.0), ("t2", 25, 100.0, 700.0),
        ("t3", 60, 100.0, 1_100.0), ("t4", 15, 100.0, 500.0),
        ("t5", 80, 100.0, 1_300.0), ("t6", 30, 100.0, 850.0),
        ("t7", 50, 100.0, 950.0), ("t8", 20, 100.0, 640.0)]

def crash() -> list:
    """A steady decline with one gap in the middle, and no randomness anywhere.

    The gap is the point. An engine that checks every round closes a position
    while its margin still covers the loss, and the insurance fund is never
    touched. Real prices jump, and a position can go from healthy to owing
    money without ever printing a price in between.
    """
    gentle = [100.0 - step for step in range(11)]        # 100 down to 90
    after = [72.0 - 0.5 * step for step in range(9)]     # gaps to 72, then drifts
    return gentle + after

def equity(contracts: int, entry: float, margin: float, price: float) -> float:
    """What the position is worth to its holder right now."""
    return margin + contracts * (price - entry)

def run(book: list = BOOK, insurance: float = INSURANCE_START) -> dict:
    """Walk the crash, closing positions that breach maintenance."""
    open_positions = {name: (contracts, entry, margin)
                      for name, contracts, entry, margin in book}
    closed, shortfalls, adl = [], 0.0, []
    for price in crash():
        for name in list(open_positions):
            contracts, entry, margin = open_positions[name]
            held = equity(contracts, entry, margin, price)
            if held < MAINTENANCE * contracts * price:
                # TODO(you): the position breached maintenance. Close it:
                #  - record (name, price) in `closed` and remove it from
                #    `open_positions`
                #  - if `held` is negative the margin did not cover the loss;
                #    that shortfall comes out of `insurance`. Add it to
                #    `shortfalls` too.
                #  - if the fund cannot cover it, take what is left, append
                #    the name to `adl`, and leave the fund at zero.
                raise NotImplementedError
    return {"closed": closed, "insurance": insurance,
            "shortfall_absorbed": shortfalls, "adl": adl,
            "still_open": list(open_positions)}

if __name__ == "__main__":
    result = run()
    print(f"{len(result['closed'])} of {len(BOOK)} positions force-closed during the crash")
    print(f"insurance fund: {INSURANCE_START:,.0f} -> {result['insurance']:,.0f}")
    print(f"shortfall absorbed: {result['shortfall_absorbed']:,.0f}")
    print(f"auto-deleveraged: {result['adl'] or 'nobody'}")

    assert len(result["closed"]) >= 6, "a crash this size must close most of the book"
    assert result["shortfall_absorbed"] > 0, \
        "some position must go through its margin, or the fund is untested"
    assert result["insurance"] < INSURANCE_START, "the fund pays for that"
    assert len(result["adl"]) == 1, \
        "exactly one position should outlive the fund and be deleveraged"
    assert result["insurance"] >= 0, "the fund never goes negative: ADL is what stops it"
    print("liquidation is not a punishment, it is the exchange closing a position "
          "while there is still something to close it with; when there is not, "
          "somebody solvent has their winning position cut instead")
