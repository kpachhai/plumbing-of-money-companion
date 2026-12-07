"""Lesson 8: who takes the other side, a book or a vault."""
import random

def trader_flow(prices: list, seed: int = 71) -> list:
    """A seeded stream of trader positions: positive is long, negative short.

    Traders lean the way the price just moved. That is not a slur on them; it is
    the single most reliable feature of retail flow, and it is what decides
    whether the vault on the other side makes money.
    """
    rng = random.Random(seed)
    flow = []
    for step, price in enumerate(prices):
        if step == 0 or price == prices[step - 1]:
            momentum = 0
        else:
            momentum = 1 if price > prices[step - 1] else -1
        flow.append(2 * momentum + rng.choice([-1, 0, 1]))
    return flow

def ranging(rounds: int = 60, seed: int = 29) -> list:
    """A choppy, mean-reverting price: every move is half taken back next round.

    This is the regime a vault wants. A trend follower reads each move as a
    signal and the move is mostly noise, so the position it puts on is wrong
    more often than not.
    """
    rng = random.Random(seed)
    level, path = 100.0, []
    for _ in range(rounds):
        level += -0.6 * (level - 100.0) + rng.uniform(-2.5, 2.5)
        path.append(level)
    return path

def trending(rounds: int = 60) -> list:
    """A price that goes one way and keeps going."""
    return [100 + 0.5 * step for step in range(rounds)]

def vault_pnl(prices: list, flow: list) -> float:
    """The vault takes the other side of every trade. What does it end up with?

    Each round the vault's position is the negative of the traders' net, and
    it is marked to the next price.
    """
    # TODO(you): walk the rounds. The traders' net position each round is
    # flow[i]; the vault holds the negative of it. Mark that position from
    # prices[i] to prices[i+1] and accumulate. Return the total.
    raise NotImplementedError

if __name__ == "__main__":
    flat_prices, trend_prices = ranging(), trending()
    flat = vault_pnl(flat_prices, trader_flow(flat_prices))
    trend = vault_pnl(trend_prices, trader_flow(trend_prices))

    print(f"vault profit and loss over 60 rounds of the same trader flow:")
    print(f"  price ranging:  {flat:>+12,.0f}")
    print(f"  price trending: {trend:>+12,.0f}")

    assert trend < 0, \
        "traders lean long into a rising market, so the vault is short into it"
    assert flat > 0, \
        "in a ranging market the same leaning is wrong at every turn, and the vault wins"
    assert flat > trend, "the two regimes are not close"
    print("the vault is not trading a view: it is the counterparty of last resort, "
          "and its profit and loss is whatever the traders' collective view was worth")
