"""Lesson 4: a perpetual has no expiry, so funding does expiry's job."""
import random

K = 0.05   # how hard the funding fee pulls, per interval

def funding_step(mark: float, index: float, k: float = K) -> tuple:
    """One interval: charge the crowded side, and let the mark be pulled."""
    # TODO(you): the funding fee is proportional to the gap: fee = k * (mark -
    # index). Positive means longs pay shorts. Paying to hold the crowded
    # side pushes the mark toward the index, so return
    # (mark - fee, fee) - the new mark and the fee charged this interval.
    raise NotImplementedError

if __name__ == "__main__":
    rng = random.Random(19)
    mark, index = 108.0, 100.0
    gaps, paid = [], 0.0
    for step in range(60):
        index *= (1 + rng.uniform(-0.004, 0.004))
        mark, fee = funding_step(mark, index)
        paid += fee
        gaps.append(abs(mark - index))
    assert gaps[-1] < gaps[0] / 4, "the loop must pull the mark toward the index"
    assert paid > 0, "longs paid, because the mark started above the index"
    print(f"gap {gaps[0]:.2f} -> {gaps[-1]:.4f} over 60 intervals; cumulative funding paid "
          f"by the crowded side {paid:.2f}")
    print("no expiry, no delivery, no arbitrage to force convergence: just a fee that "
          "makes standing on the crowded side expensive")
