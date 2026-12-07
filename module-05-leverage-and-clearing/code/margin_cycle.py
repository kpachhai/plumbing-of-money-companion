"""Lesson 12: initial and variation margin - collateral in motion."""
import random

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

INITIAL_MARGIN = 1_000.0
MAINTENANCE = 700.0
CONTRACTS = 60

def run_cycle(prices: list) -> dict:
    """Daily variation margin, with a call whenever the balance falls short."""
    balance, calls, paid, received = INITIAL_MARGIN, 0, 0.0, 0.0
    for yesterday, today in zip(prices, prices[1:]):
        # TODO(you): each day, the position gains or loses
        #     (today - yesterday) * CONTRACTS
        # Add it to the balance, and track it in `received` when positive or
        # `paid` when negative (as a positive amount). Then, if the balance
        # has fallen below MAINTENANCE, count a call and top the balance
        # back up to INITIAL_MARGIN.
        raise NotImplementedError
    return {"balance": balance, "calls": calls, "paid": paid, "received": received}

if __name__ == "__main__":
    rng = random.Random(31)
    prices = [100.0]
    for _ in range(30):
        prices.append(prices[-1] * (1 + rng.uniform(-0.025, 0.022)))
    result = run_cycle(prices)
    assert result["calls"] == 2, "this seeded path falls far enough to call twice"
    assert result["balance"] >= MAINTENANCE, "after any call the balance is restored"
    net = result["received"] - result["paid"]
    expected = (prices[-1] - prices[0]) * CONTRACTS
    assert abs(net - expected) < 1e-6, \
        "variation margin over the cycle equals the whole price move: nothing accrues unpaid"
    print(f"30 days, {result['calls']} margin call(s); paid {result['paid']:,.2f}, "
          f"received {result['received']:,.2f}, net {net:+,.2f}")
    print(f"price moved {prices[0]:.2f} -> {prices[-1]:.2f}; the loss was collected daily "
          f"rather than allowed to accumulate, which is the whole point of variation margin")
