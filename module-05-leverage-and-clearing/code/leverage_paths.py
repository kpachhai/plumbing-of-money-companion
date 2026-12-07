"""Lesson 3: leverage multiplies every move, and names the fatal one."""
import random

START = 100.0

def equity_path(returns: list, leverage: float) -> list:
    """Equity through a price path at a given leverage."""
    equity, exposure = START, START * leverage
    borrowed, path = exposure - equity, [equity]
    for r in returns:
        exposure *= (1 + r)
        equity = exposure - borrowed
        path.append(equity)
    return path

def wipeout_move(leverage: float) -> float:
    """The single adverse move that erases the whole deposit."""
    # TODO(you): at leverage L the position is L times the deposit, so a move
    # of x changes equity by L*x*deposit. Return the (negative) x at which
    # that equals the whole deposit: the move that leaves nothing.
    raise NotImplementedError

if __name__ == "__main__":
    rng = random.Random(19)
    returns = [rng.uniform(-0.03, 0.032) for _ in range(50)]
    for lev in (2.0, 5.0, 10.0):
        path = equity_path(returns, lev)
        wipe = wipeout_move(lev)
        print(f"{lev:>4.0f}x  equity {path[0]:>6.1f} -> {path[-1]:>7.1f}   "
              f"wiped out by a {wipe:.1%} move against you")
        assert abs(wipeout_move(lev) + 1 / lev) < 1e-12
    assert wipeout_move(10.0) > wipeout_move(2.0), \
        "more leverage means a smaller move is fatal (both are negative)"
    print("the deposit is the whole cushion: at ten times, a ten percent move against "
          "you is the end of it")
