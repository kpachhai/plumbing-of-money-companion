"""Lesson 8: basis points - the toll stack, and why small payments pay more.

This is the arithmetic behind the lesson's fx-toll-booth widget: the same
formula, with constants where the widget has sliders. A corridor charges a
flat fee at every hop plus an FX margin that scales with size; re-express
the whole stack in basis points and the corridor's real price appears -
brutally different for a small payment and a large one.
"""

HOPS = 3             # the canonical corridor: origin, two correspondents, destination
FLAT_FEE = 5         # each hop's flat toll, in corridor currency (lesson 6)
FX_MARGIN_BPS = 50   # the FX desk's cut: the lesson 7 half-spread, kept as bps
SMALL, LARGE = 200, 10_000


def toll_stack(notional: int) -> tuple[float, float, float, float]:
    """One corridor's full toll on `notional`: (flat, fx, total, total in bps)."""
    # TODO(you): assemble one corridor's toll on `notional`:
    #   flat      - every hop charges its flat fee: HOPS * FLAT_FEE;
    #   fx        - the FX desk's cut scales with size:
    #               notional * FX_MARGIN_BPS / 10_000;
    #   total     - flat + fx;
    #   total_bps - the whole stack re-expressed as basis points of the
    #               payment: total * 10_000 / notional.
    # Return (flat, fx, total, total_bps). Keep the arithmetic in exactly
    # this shape and every result lands exactly; the assertions below
    # compare with ==.
    raise NotImplementedError


def print_stack(notional: int, flat: float, fx: float,
                total: float, total_bps: float) -> None:
    print(f"toll stack for a payment of {notional:,}")
    print(f"  flat fees  ({HOPS} hops x {FLAT_FEE}) {flat:10.2f}")
    print(f"  fx margin  ({FX_MARGIN_BPS} bps)     {fx:10.2f}")
    print(f"  total                   {total:10.2f}   = {total_bps:.0f} bps of the payment")


if __name__ == "__main__":
    small = toll_stack(SMALL)
    large = toll_stack(LARGE)
    print_stack(SMALL, *small)
    print_stack(LARGE, *large)

    assert small[0] == large[0] == HOPS * FLAT_FEE, \
        "the flat part of the stack does not care how much you send"
    assert small[2] == 16.0 and large[2] == 65.0, \
        "in currency the large payment pays more: its FX margin scales with size"
    assert small[3] == 800.0 and large[3] == 65.0, \
        "in percentage terms the ranking flips: 800 bps against 65 bps"
    assert small[3] >= 12 * large[3], \
        "the small payment's percentage cost is a twelvefold multiple of the " \
        "large one's: the flat fees loom huge over a small notional"

    print(f"same corridor, same tolls: the {SMALL:,} payment pays "
          f"{small[3]:.0f} bps and the {LARGE:,} payment pays {large[3]:.0f} bps - "
          f"flat fees shrink for no one, so the smallest payments pay the "
          f"steepest rate")
