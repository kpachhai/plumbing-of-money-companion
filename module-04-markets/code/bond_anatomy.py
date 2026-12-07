"""Lesson 5: a bond is a schedule of promises, written down."""

BOND = {"face": 100.0, "coupon_rate": 0.04, "years": 5}

def cash_flows(bond: dict) -> list:
    """Every payment the bond promises, as (year, amount) pairs."""
    # TODO(you): return [(1, coupon), (2, coupon), ..., (n, coupon + face)].
    # The coupon is face * coupon_rate, paid once a year; the face comes
    # back with the final coupon and never before.
    raise NotImplementedError

if __name__ == "__main__":
    flows = cash_flows(BOND)
    assert len(flows) == 5, "one payment a year for five years"
    assert flows[0] == (1, 4.0), "the first four years pay the coupon alone"
    assert flows[-1] == (5, 104.0), "the last pays the coupon and the face back"
    assert round(sum(amount for _, amount in flows), 2) == 120.0

    for year, amount in flows:
        bar = "#" * int(amount / 2)
        print(f"year {year}: {amount:>7.2f}  {bar}")
    print("a bond is not a thing but a schedule: four small promises and one "
          "large one, and every question about it is a question about these")
