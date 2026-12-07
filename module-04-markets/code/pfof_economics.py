"""Lesson 16: who pays for free trading - the arithmetic of the flow."""

ORDERS = 10_000
SHARES_PER_ORDER = 100
HALF_SPREAD = 0.010          # what the customer would pay at the touch
IMPROVEMENT = 0.005          # what the wholesaler executes better than that
BROKER_REBATE = 0.0015       # paid to the broker, per share

def split_per_share(half_spread: float, improvement: float, rebate: float) -> dict:
    """Divide the half-spread between the three parties, per share."""
    # TODO(you): return {"customer": ..., "broker": ..., "wholesaler": ...}.
    # The customer keeps the improvement. The broker keeps the rebate. The
    # wholesaler keeps whatever is left of the half-spread after both.
    raise NotImplementedError

if __name__ == "__main__":
    split = split_per_share(HALF_SPREAD, IMPROVEMENT, BROKER_REBATE)
    assert abs(sum(split.values()) - HALF_SPREAD) < 1e-12, \
        "the half-spread is shared out, not conjured: the three parts are all of it"
    assert split["customer"] == 0.005 and split["broker"] == 0.0015
    assert abs(split["wholesaler"] - 0.0035) < 1e-12

    shares = ORDERS * SHARES_PER_ORDER
    print(f"over {ORDERS:,} orders of {SHARES_PER_ORDER} shares ({shares:,} shares):")
    for party in ("customer", "broker", "wholesaler"):
        print(f"  {party:11s} {split[party]:>8.4f} per share = {split[party] * shares:>12,.2f}")
    print("the trade was free and it was not costless: the customer's saving, "
          "the broker's rebate and the wholesaler's edge are one spread, split three ways")
