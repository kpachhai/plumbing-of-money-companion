"""Lesson 8: strategies are payoffs composed, nothing more."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from option_payoff import payoff

PRICES = [60.0, 80.0, 95.0, 100.0, 105.0, 120.0, 140.0]

def iron_condor(spot: float) -> float:
    """Sell a 95/105 strangle, buy an 80/120 strangle to cap both tails."""
    legs = [("put", "short", 95.0), ("call", "short", 105.0),
            ("put", "long", 80.0), ("call", "long", 120.0)]
    return sum(payoff(kind, side, spot, strike, 4.0) for kind, side, strike in legs)

if __name__ == "__main__":
    results = {s: iron_condor(s) for s in PRICES}
    for spot, pnl in results.items():
        print(f"spot {spot:>6.1f}   profit {pnl:>+7.2f}")
    worst = min(results.values())
    assert worst > -100.0, "both tails are capped: the worst case is bounded, by construction"
    assert results[100.0] == max(results.values()), "the best case is the quiet middle"
    assert results[60.0] == results[140.0], "the wings are symmetric here"
    print(f"best {max(results.values()):+.2f} in the middle, worst {worst:+.2f} in the "
          f"tails: bounded on both sides because the wings were bought, not borrowed")
