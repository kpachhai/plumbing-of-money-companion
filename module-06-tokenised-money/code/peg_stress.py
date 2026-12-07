"""Lesson 8: when the peg breaks - two failure shapes, one simulator."""
import random

PAR = 1.0
DEPTH = 2_000_000.0     # how much net selling moves the price, stylised
CAPACITY = 60_000.0     # how much an arbitrageur can redeem per round

def run(gated: bool, impairment: float, rounds: int = 40) -> list:
    """The lesson-7 loop under a redemption rush, with two things that can go wrong.

    `gated` shuts the redemption window. `impairment` is the fraction of the
    reserves that turned out not to be there.
    """
    rng = random.Random(43)
    net_demand, path = -150_000.0, []
    for _ in range(rounds):
        price = PAR + net_demand / DEPTH
        path.append(price)
        # TODO(you): the arbitrageur repairs the price by buying below par and
        # redeeming, which needs the window open (not `gated`) and a price
        # below what a dollar of reserves is really worth, PAR * (1 - impairment).
        # When both hold, redeem enough to close the gap but no more:
        # add min(CAPACITY, (floor - price) * DEPTH) to net_demand. Overshooting
        # past par would be buying above what redemption pays, which nobody does.
        raise NotImplementedError
        net_demand += rng.uniform(-12_000, 6_000)
    return path

if __name__ == "__main__":
    healthy = run(gated=False, impairment=0.0)
    weekend = run(gated=True, impairment=0.0)
    broken = run(gated=False, impairment=0.10)

    assert healthy[0] < PAR, "the rush pushes every issuer below par at first"
    assert abs(healthy[-1] - PAR) < 0.01, \
        "sound reserves plus an open window: arbitrage repairs the peg"
    assert min(weekend) < min(healthy) and weekend[-1] < 0.90, \
        "gating removes the repair mechanism, so the price just drifts"
    assert 0.88 < broken[-1] < 0.93, \
        "impaired reserves settle near what a token is actually worth, not at par"
    assert broken[-1] > weekend[-1], \
        "an open window still helps, even when the backing is short"

    for name, path in (("sound, window open", healthy),
                       ("sound, window gated", weekend),
                       ("reserves impaired 10%", broken)):
        print(f"{name:>22}: start {path[0]:.4f}  low {min(path):.4f}  close {path[-1]:.4f}")
    print("two different failures that look identical from the outside: a gate makes a "
          "sound issuer trade like a broken one, and broken backing settles at what the "
          "reserves are actually worth however open the window is")
