"""Lesson 9: the yield curve - one rate per tenor, and what it does to a price."""

CURVES = {
    "upward":   {1: 0.030, 2: 0.035, 3: 0.040, 4: 0.045, 5: 0.050},
    "flat":     {1: 0.040, 2: 0.040, 3: 0.040, 4: 0.040, 5: 0.040},
    "inverted": {1: 0.050, 2: 0.045, 3: 0.040, 4: 0.035, 5: 0.030},
}
BOND = {"face": 100.0, "coupon_rate": 0.04, "years": 5}

def cash_flows(bond: dict) -> list:
    coupon = bond["face"] * bond["coupon_rate"]
    flows = [(year, coupon) for year in range(1, bond["years"])]
    flows.append((bond["years"], coupon + bond["face"]))
    return flows

def price_off_curve(bond: dict, curve: dict) -> float:
    """Discount each promised payment at the rate for ITS OWN tenor."""
    # TODO(you): sum amount / (1 + curve[year]) ** year over the bond's flows.
    # One rate per tenor, not one rate for the bond: that is what makes it
    # a curve rather than a number.
    raise NotImplementedError

if __name__ == "__main__":
    prices = {name: price_off_curve(BOND, curve) for name, curve in CURVES.items()}
    assert abs(prices["flat"] - 100.0) < 1e-9, \
        "a 4% bond off a flat 4% curve prices at exactly its face"
    assert prices["upward"] < prices["flat"] < prices["inverted"], \
        "the final payment is the biggest, so the far end of the curve decides most"

    for name in ("upward", "flat", "inverted"):
        print(f"{name:9s} curve prices the same 5-year bond at {prices[name]:>8.4f}")
    cheapest = min(prices, key=prices.get)
    print(f"cheapest off the {cheapest} curve: one bond, one set of promises, "
          f"three prices - the curve is the price")
