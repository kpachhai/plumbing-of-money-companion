"""Lesson 5: an option is a right, and the premium is what the right costs."""

STRIKE = 100.0
PREMIUM = 6.0
PRICES = [70.0, 90.0, 100.0, 110.0, 130.0]

def payoff(kind: str, side: str, spot: float,
           strike: float = STRIKE, premium: float = PREMIUM) -> float:
    """Profit at expiry for one contract, premium included."""
    # TODO(you): a long call earns max(spot - strike, 0) - premium; a long put
    # earns max(strike - spot, 0) - premium. A short is the exact negative
    # of the matching long, because the premium changes hands between them.
    raise NotImplementedError

if __name__ == "__main__":
    for spot in PRICES:
        row = {f"{s} {k}": payoff(k, s, spot) for k in ("call", "put") for s in ("long", "short")}
        print("spot {:>6.1f}  ".format(spot) +
              "  ".join(f"{name} {v:>+7.1f}" for name, v in row.items()))
    assert payoff("call", "long", 70.0) == -PREMIUM, "a right you decline costs only the premium"
    assert payoff("call", "long", 130.0) == 30.0 - PREMIUM
    assert payoff("put", "long", 70.0) == 30.0 - PREMIUM
    for spot in PRICES:
        for kind in ("call", "put"):
            assert abs(payoff(kind, "long", spot) + payoff(kind, "short", spot)) < 1e-9, \
                "every option is zero sum between buyer and seller"
    print("the buyer's loss is capped at the premium and the seller's is not: that "
          "asymmetry is the whole instrument")
