"""Lesson 8: duration - how hard a bond's price moves when rates move."""

def cash_flows(face: float, coupon_rate: float, years: int) -> list:
    coupon = face * coupon_rate
    flows = [(year, coupon) for year in range(1, years)]
    flows.append((years, coupon + face))
    return flows

def yield_to_price(face: float, coupon_rate: float, years: int, ytm: float) -> float:
    return sum(amount / (1 + ytm) ** year
               for year, amount in cash_flows(face, coupon_rate, years))

def modified_duration(face: float, coupon_rate: float, years: int, ytm: float) -> float:
    """Price sensitivity, measured rather than derived: nudge the yield one
    basis point each way and see how far the price moves."""
    # TODO(you): a finite difference. Price the bond one basis point (0.0001)
    # above and below `ytm`, take (price_down - price_up) / (2 * 0.0001),
    # and divide by the price at `ytm` to express it per unit of price.
    # The result is years-like, and always positive.
    raise NotImplementedError

if __name__ == "__main__":
    short = modified_duration(100.0, 0.04, 2, 0.04)
    long_ = modified_duration(100.0, 0.04, 10, 0.04)
    assert 1.8 < short < 2.0, short
    assert 7.9 < long_ < 8.3, long_
    assert long_ > short, "the longer bond feels the same rate move harder"

    for label, years, duration in (("2-year", 2, short), ("10-year", 10, long_)):
        move = duration * 0.01 * 100
        print(f"{label:8s} modified duration {duration:>5.2f}  "
              f"-> a 100 basis point rise costs about {move:>5.2f} per 100 of price")
    assert abs(long_ / short - 4.0) < 1.0, "roughly four times the sensitivity"
    print("duration is a sensitivity, not a date: it says what a rate move "
          "does to your price, which is the only thing a holder feels")
