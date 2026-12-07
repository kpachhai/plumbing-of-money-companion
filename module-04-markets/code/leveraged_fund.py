"""Lesson 14: leverage - the same returns, amplified until they are fatal."""
import random

LEVERAGE = 3.0
FINANCING_PER_PERIOD = 0.0004
MAINTENANCE = 0.25

def build_returns() -> list:
    """A seeded stream with a deliberate crash block: markets do this."""
    rng = random.Random(13)
    returns = [rng.uniform(-0.02, 0.025) for _ in range(60)]
    returns[40:43] = [-0.08, -0.07, -0.06]
    return returns

def run_levered(returns: list, leverage: float) -> tuple:
    """Track equity under leverage.

    Returns (equity path, ratio path, first breach index). The ratio is
    equity over exposure: the fraction of the position that is actually
    yours, and the number the margin clerk watches.
    """
    equity, exposure = 100.0, 100.0 * leverage
    borrowed = exposure - equity
    path, ratios, breach = [equity], [equity / exposure], None
    for step, r in enumerate(returns):
        # TODO(you): the exposure moves with the market and the borrowing costs:
        #   exposure = exposure * (1 + r)
        #   borrowed = borrowed * (1 + FINANCING_PER_PERIOD)
        #   equity   = exposure - borrowed
        # The lender's money is repaid first, which is what makes equity
        # the residual - and why it disappears fastest.
        raise NotImplementedError
        path.append(equity)
        ratios.append(equity / exposure if exposure > 0 else 0.0)
        if breach is None and exposure > 0 and equity / exposure < MAINTENANCE:
            breach = step
        if equity <= 0:
            break
    return path, ratios, breach

if __name__ == "__main__":
    returns = build_returns()
    flat_path, flat_ratios, flat_breach = run_levered(returns, 1.0)
    levered_path, levered_ratios, levered_breach = run_levered(returns, LEVERAGE)

    assert flat_breach is None, "an unlevered holder can never be margin called"
    assert flat_ratios[-1] == 1.0, "unlevered, all of the position is yours"
    assert levered_breach is not None, "the levered one is called eventually"

    # The interesting part, and not what you would guess: the crash itself
    # did not do it. Read the ratios on either side of the crash block.
    before_crash = levered_ratios[40]
    after_crash = levered_ratios[43]
    assert before_crash > MAINTENANCE and after_crash > MAINTENANCE, \
        "three crash days at 3x hurt badly and still cleared the maintenance line"
    assert levered_breach > 42, \
        "the call came later: small losses on a position still three times too big"

    print(f"unlevered: {flat_path[0]:.2f} -> {flat_path[-1]:.2f}, never called")
    print(f"{LEVERAGE:.0f}x levered: {levered_path[0]:.2f} -> {levered_path[-1]:.2f}, "
          f"called on day {levered_breach}")
    print(f"  ratio before the crash  {before_crash:.4f}")
    print(f"  ratio after the crash   {after_crash:.4f}  (survived, just)")
    print(f"  ratio at the call       {levered_ratios[levered_breach + 1]:.4f}")
    print("the crash was survivable and the grind was not: leverage does not "
          "only add risk to the bad day, it removes your margin for ordinary ones")
