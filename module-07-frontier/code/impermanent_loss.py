"""Lesson 3: what a liquidity provider actually earns."""
import math

FEE = 0.003              # 30 basis points, the common pool fee
START_CASH, START_BONDS = 1_000_000.0, 10_000.0   # spot 100.00

def rebalance(cash: float, bonds: float, external: float, fee: float) -> tuple:
    """An arbitrageur trades the pool until its price matches the outside world.

    Returns the new balances and the fee income that trade paid the pool.
    """
    k = cash * bonds
    target_cash = math.sqrt(k * external)
    if abs(target_cash - cash) < 1e-9:
        return cash, bonds, 0.0
    if target_cash > cash:                       # the pool must take cash in
        cash_in = (target_cash - cash) / (1 - fee)
        fee_paid = cash_in * fee
        cash = cash + cash_in - fee_paid
    else:                                        # the pool gives cash out
        cash_out = cash - target_cash
        fee_paid = cash_out * fee / (1 - fee)
        cash = target_cash
    return cash, k / cash, fee_paid

def run(path: list, fee: float = FEE) -> dict:
    """Walk a price path, letting arbitrage keep the pool honest at each step."""
    cash, bonds, fees = START_CASH, START_BONDS, 0.0
    for external in path:
        cash, bonds, paid = rebalance(cash, bonds, external, fee)
        fees += paid
    final = path[-1]
    # TODO(you): return a dict with
    #   "pool": the pool's value in cash terms, cash + bonds * final
    #   "hold": what the same starting tokens would be worth untouched
    #   "impermanent_loss": pool/hold - 1, ignoring fees (it is negative)
    #   "fees": the fee income accumulated above
    #   "net_vs_hold": pool + fees - hold
    raise NotImplementedError

ROUND_TRIP = [100, 120, 150, 120, 100]
TREND = [100, 120, 150, 180, 200]

if __name__ == "__main__":
    trip, trend = run(ROUND_TRIP), run(TREND)
    for name, r in (("price returns to where it started", trip),
                    ("price doubles and stays there", trend)):
        print(f"{name}:")
        print(f"   pool value {r['pool']:>12,.0f}   holding instead {r['hold']:>12,.0f}   "
              f"impermanent loss {r['impermanent_loss']:>7.2%}")
        print(f"   fees earned {r['fees']:>11,.0f}   net against holding "
              f"{r['net_vs_hold']:>+11,.0f}")

    assert abs(trip["impermanent_loss"]) < 1e-6, \
        "a round trip leaves no impermanent loss: it was never permanent"
    assert trip["net_vs_hold"] > 0, "so the round trip's fees are pure profit"
    assert trend["impermanent_loss"] < -0.05, \
        "a doubling costs a provider real value against simply holding"
    assert trend["fees"] > 0 and trend["net_vs_hold"] < 0, \
        "and on this path the fees do not cover it"
    assert abs(trend["impermanent_loss"] - (2 * math.sqrt(2) / 3 - 1)) < 1e-6, \
        "the loss matches the closed form for a doubling"
    print("impermanent loss is the cost of being on the wrong side of every move, "
          "and fee income is the payment for it: only the difference is a yield")
