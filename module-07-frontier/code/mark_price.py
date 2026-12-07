"""Lesson 9: a price an attacker cannot shove."""
import random

SPIKE_AT, SPIKE_TO = 30, 60.0        # one tick, far below the market
MAINTENANCE = 80.0                    # liquidate below this

def series(seed: int = 83, rounds: int = 60) -> tuple:
    """An index price and a local price that mostly agree."""
    rng = random.Random(seed)
    index, local = [], []
    level = 100.0
    for _ in range(rounds):
        level *= 1 + rng.uniform(-0.004, 0.004)
        index.append(level)
        local.append(level * (1 + rng.uniform(-0.001, 0.001)))
    local[SPIKE_AT] = SPIKE_TO        # somebody hits the local book, once
    return index, local

def mark_price(index: list, local: list, weight: float = 0.2,
               window: int = 5) -> list:
    """Blend the index with a smoothed local price.

    `weight` is how much the local price counts; `window` is how many rounds
    of it are averaged before it counts at all.
    """
    # TODO(you): for each round, average the last `window` local prices (fewer
    # at the start), then blend: weight * that average + (1 - weight) * index.
    # The averaging is what makes a one-tick spike cost the attacker its full
    # size for only a fraction of a round's influence.
    raise NotImplementedError

def liquidations(prices: list, level: float = MAINTENANCE) -> list:
    return [i for i, price in enumerate(prices) if price < level]

if __name__ == "__main__":
    index, local = series()
    mark = mark_price(index, local)

    raw_hits = liquidations(local)
    mark_hits = liquidations(mark)

    print(f"the local price is shoved to {SPIKE_TO:.0f} at round {SPIKE_AT}")
    print(f"  liquidating on the local price: {len(raw_hits)} liquidation(s) at {raw_hits}")
    print(f"  liquidating on the mark price:  {len(mark_hits)} liquidation(s)")
    print(f"  the mark at round {SPIKE_AT} is {mark[SPIKE_AT]:.2f}, "
          f"against a local print of {local[SPIKE_AT]:.2f}")

    assert raw_hits == [SPIKE_AT], "the raw local price fires on the single spike"
    assert mark_hits == [], "the mark price does not"
    assert mark[SPIKE_AT] > MAINTENANCE, "which is the whole point"
    assert abs(mark[10] - index[10]) < 1.0, \
        "and away from the spike the mark still tracks the market closely"
    print("a liquidation trigger is an attack surface: any price one trade can move "
          "is a price somebody will move on purpose, so the trigger reads a slower one")
