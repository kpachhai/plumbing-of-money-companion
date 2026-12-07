"""Lesson 16: three tokens that look alike and promise different things."""
import random

def run(seed: int = 53, days: int = 60) -> dict:
    """A stablecoin, a tokenised money market fund and a tokenised Treasury."""
    rng = random.Random(seed)
    stable, mmf, bill = [1.0], [1.0], [1.0]
    for day in range(days):
        # TODO(you): each day,
        #   the stablecoin stays at 1.0 (a fixed promise, sound issuer);
        #   the MMF accrues a daily yield: multiply by (1 + 0.04/365);
        #   the tokenised bill accrues the same yield but is also marked to
        #     market, so multiply by (1 + 0.04/365 + rng.uniform(-0.0006, 0.0006)).
        # Append each to its list.
        raise NotImplementedError
    return {"stablecoin": stable, "mmf": mmf, "treasury": bill}

if __name__ == "__main__":
    paths = run()
    stable, mmf, bill = paths["stablecoin"], paths["mmf"], paths["treasury"]
    assert all(abs(p - 1.0) < 0.002 for p in stable), \
        "a stablecoin promises a fixed one and holds it while it is sound"
    assert mmf[-1] > 1.0 and bill[-1] > 1.0, "both earn the same yield over the period"
    assert abs(mmf[-1] - 1.0) < 0.02, "sixty days of yield is a small number"
    assert all(b >= a for a, b in zip(mmf, mmf[1:])), \
        "accrual only ever goes forwards: a fund's share price does not fall on good news"
    assert any(b < a for a, b in zip(bill, bill[1:])), \
        "a bill is marked to market, so its price falls on the days rates rise"
    print(f"stablecoin  {stable[0]:.4f} -> {stable[-1]:.4f}  (a fixed promise)")
    print(f"tokenised MMF {mmf[0]:.4f} -> {mmf[-1]:.4f}  (accrues yield, aims at par)")
    print(f"tokenised bill {bill[0]:.4f} -> {bill[-1]:.4f}  (a price that moves with rates)")
    print("all three are tokens and only one promises you exactly a dollar back: what a "
          "token is worth is decided by the promise behind it, not by the container")
