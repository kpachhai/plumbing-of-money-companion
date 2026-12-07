"""Lesson 7: price and yield are one number, seen from two sides."""
import random

def cash_flows(face: float, coupon_rate: float, years: int) -> list:
    coupon = face * coupon_rate
    flows = [(year, coupon) for year in range(1, years)]
    flows.append((years, coupon + face))
    return flows

def yield_to_price(face: float, coupon_rate: float, years: int, ytm: float) -> float:
    """Discount every promised payment at `ytm` and add them up."""
    return sum(amount / (1 + ytm) ** year
               for year, amount in cash_flows(face, coupon_rate, years))

def price_to_yield(face: float, coupon_rate: float, years: int, price: float) -> float:
    """The yield that makes the discounted flows equal `price`."""
    # TODO(you): bisection. Price falls as yield rises, so bracket the answer
    # between lo = -0.99 and hi = 10.0, take the midpoint, price it, and
    # keep the half that still contains `price`. Stop when the bracket is
    # narrower than 1e-12, and return the midpoint.
    raise NotImplementedError

if __name__ == "__main__":
    par = yield_to_price(100.0, 0.04, 5, 0.04)
    assert abs(par - 100.0) < 1e-9, \
        "discount a 4% bond at 4% and it is worth exactly its face"
    assert yield_to_price(100.0, 0.04, 5, 0.06) < 100.0 < yield_to_price(100.0, 0.04, 5, 0.02), \
        "the seesaw: rates up, price down"

    rng = random.Random(13)
    worst = 0.0
    for _ in range(100):
        face = 100.0
        coupon_rate = rng.uniform(0.0, 0.10)
        years = rng.randint(1, 30)
        ytm = rng.uniform(0.001, 0.15)
        price = yield_to_price(face, coupon_rate, years, ytm)
        back = price_to_yield(face, coupon_rate, years, price)
        worst = max(worst, abs(back - ytm))
    assert worst < 1e-8, f"round-trip error {worst}"

    print(f"100 bonds priced and un-priced: worst round-trip error {worst:.2e}")
    print(f"a 4% bond at a 6% yield prices at {yield_to_price(100.0, 0.04, 5, 0.06):.4f}")
    print("quoting the price and quoting the yield say the same thing; the "
          "yield is just the price expressed as what you will earn")
