"""Lesson 6: a toy pricer - what a premium is actually buying."""

def binomial_call(spot: float, strike: float, vol: float, years: float,
                  rate: float = 0.0, steps: int = 60) -> float:
    """Price a European call by backwards induction over a recombining tree."""
    dt = years / steps
    up = 1 + vol * (dt ** 0.5)
    down = 1 / up
    p = ((1 + rate * dt) - down) / (up - down)   # risk-neutral step probability
    values = [max(spot * up ** j * down ** (steps - j) - strike, 0.0)
              for j in range(steps + 1)]
    for _ in range(steps):
        values = [(p * values[j + 1] + (1 - p) * values[j]) / (1 + rate * dt)
                  for j in range(len(values) - 1)]
    return values[0]

def intrinsic(spot: float, strike: float) -> float:
    return max(spot - strike, 0.0)

if __name__ == "__main__":
    at_money = binomial_call(100.0, 100.0, 0.30, 1.0)
    assert 10.0 < at_money < 14.0, at_money
    deep_out = binomial_call(100.0, 200.0, 0.30, 1.0)
    assert deep_out < 0.5, deep_out
    assert binomial_call(100.0, 100.0, 0.30, 1.0) > binomial_call(100.0, 100.0, 0.10, 1.0), \
        "more volatility is worth more to the holder of a right"
    assert binomial_call(100.0, 100.0, 0.30, 1.0) > binomial_call(100.0, 100.0, 0.30, 0.25), \
        "more time is worth more too"
    for strike in (80.0, 100.0, 120.0):
        price = binomial_call(100.0, strike, 0.30, 1.0)
        ins = intrinsic(100.0, strike)
        print(f"strike {strike:>6.1f}  premium {price:>6.3f} = intrinsic {ins:>5.1f} "
              f"+ time value {price - ins:>6.3f}")
    print("time value peaks at the money and melts as expiry nears: the premium is "
          "mostly a price on uncertainty")
