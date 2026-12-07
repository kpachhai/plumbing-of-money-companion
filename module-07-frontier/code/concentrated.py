"""Lesson 4: concentrating liquidity, and the day the price leaves the range."""
import math

FEE = 0.003
CAPITAL = 1_000_000.0            # the same money, deployed two ways
LOW, HIGH = 90.0, 110.0          # the concentrated position's range

def full_range_liquidity(capital: float, price: float) -> float:
    """Liquidity depth for capital spread across every price from 0 to infinity."""
    return capital / (2 * math.sqrt(price))

def concentrated_liquidity(capital: float, price: float,
                           low: float = LOW, high: float = HIGH) -> float:
    """The same capital, active only between `low` and `high`.

    Restricting the range multiplies the depth by roughly the reciprocal of
    the range's width in root-price terms; outside it, the position is
    entirely one token and earns nothing.
    """
    # TODO(you): the depth multiple for a range is
    #   sqrt(price) / (sqrt(price) - sqrt(low))  when the range is symmetric
    # enough to use the lower edge. Return the full-range liquidity for this
    # capital multiplied by that factor.
    raise NotImplementedError

def fees_earned(liquidity: float, volume: float, in_range: bool) -> float:
    return liquidity * volume * FEE / 1e6 if in_range else 0.0

PATH = [100, 102, 98, 105, 95, 108, 112, 118, 115, 120]   # leaves the range at step 6
DAILY_VOLUME = 2_000_000.0

if __name__ == "__main__":
    spot = PATH[0]
    wide = full_range_liquidity(CAPITAL, spot)
    tight = concentrated_liquidity(CAPITAL, spot)
    multiple = tight / wide
    print(f"same {CAPITAL:,.0f} of capital: full range depth {wide:,.0f}, "
          f"concentrated {tight:,.0f} ({multiple:.1f}x)")

    wide_fees = tight_fees = 0.0
    left_at = None
    for day, price in enumerate(PATH):
        in_range = LOW <= price <= HIGH
        if not in_range and left_at is None:
            left_at = day
        wide_fees += fees_earned(wide, DAILY_VOLUME, True)
        tight_fees += fees_earned(tight, DAILY_VOLUME, in_range)

    print(f"the price leaves the range on day {left_at}, and the concentrated "
          f"position stops earning from then on")
    print(f"fees over {len(PATH)} days: full range {wide_fees:,.2f}, "
          f"concentrated {tight_fees:,.2f}")

    assert multiple > 5, "a narrow range should multiply depth several times over"
    assert left_at is not None, "this path must leave the range: that is the lesson"
    assert tight_fees > wide_fees, \
        "even stopping early, the concentrated position earns more here"
    idle = len(PATH) - left_at
    assert idle >= 4, "and it spends a good part of the path earning nothing at all"
    print("concentration is leverage on your fee income, paid for with attention: "
          "the position that earns most is the one somebody has to keep moving")
