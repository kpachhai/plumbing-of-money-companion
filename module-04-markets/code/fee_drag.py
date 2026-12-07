"""Lesson 13: the fee, compounded - what stewardship costs over a lifetime."""
import random

YEARS = 30
START = 10_000.0
PASSIVE_FEE = 0.0007   # 7 basis points, stylised
ACTIVE_FEE = 0.0100    # 100 basis points, stylised

def grow(start: float, returns: list, annual_fee: float) -> float:
    """Compound `start` through `returns`, charging `annual_fee` each year."""
    # TODO(you): each year, apply the market return, then charge the fee on
    # the resulting balance: value = value * (1 + r) * (1 - annual_fee).
    # Return the final value.
    raise NotImplementedError

if __name__ == "__main__":
    rng = random.Random(13)
    returns = [rng.uniform(-0.08, 0.16) for _ in range(YEARS)]

    gross = grow(START, returns, 0.0)
    passive = grow(START, returns, PASSIVE_FEE)
    active = grow(START, returns, ACTIVE_FEE)

    assert gross > passive > active, "every basis point compounds against you"
    drag = passive - active
    assert drag > START * 0.15, "a one percent fee is not a one percent difference"

    print(f"before any fee          {gross:>12,.2f}")
    print(f"at    7 basis points    {passive:>12,.2f}")
    print(f"at  100 basis points    {active:>12,.2f}")
    print(f"the difference, on identical returns: {drag:>12,.2f} "
          f"({drag / gross:.1%} of the pot)")
    print("the fee is charged on the balance, not the gain, so it compounds "
          "exactly like a return - just in the manager's direction")
