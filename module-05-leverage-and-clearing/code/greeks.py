"""Lesson 7: the Greeks - an option's dashboard, by finite difference."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from binomial_pricer import binomial_call

def greeks(spot: float, strike: float, vol: float, years: float) -> dict:
    """Delta, gamma, vega and theta, all measured rather than derived."""
    # TODO(you): nudge one input at a time and reprice.
    # delta: (price(spot+h) - price(spot-h)) / (2h), h = 0.5
    # gamma: (price(spot+h) - 2*price(spot) + price(spot-h)) / h**2
    # vega:  (price(vol+0.01) - price(vol-0.01)) / 2, per point of vol
    # theta: price(years - 1/365) - price(years), the cost of one day
    # Return them in a dict with those four keys.
    raise NotImplementedError

if __name__ == "__main__":
    at_money = greeks(100.0, 100.0, 0.30, 1.0)
    assert 0.40 < at_money["delta"] < 0.70, at_money["delta"]
    assert at_money["gamma"] > 0, "gamma is positive for a long option"
    assert at_money["vega"] > 0, "more volatility is worth more"
    assert at_money["theta"] < 0, "waiting costs the holder"
    deep_in = greeks(160.0, 100.0, 0.30, 1.0)
    deep_out = greeks(60.0, 100.0, 0.30, 1.0)
    assert deep_in["delta"] > 0.9 and deep_out["delta"] < 0.1
    assert at_money["gamma"] > deep_in["gamma"], "gamma is largest at the money"
    for name, g in (("deep out", deep_out), ("at the money", at_money), ("deep in", deep_in)):
        print(f"{name:>13}: delta {g['delta']:>6.3f}  gamma {g['gamma']:>7.4f}  "
              f"vega {g['vega']:>7.3f}  theta {g['theta']:>7.3f}")
    print("every number came from nudging one input and repricing: the same finite "
          "difference module 4 used for duration")
