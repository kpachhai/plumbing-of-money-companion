"""Lesson 6: a dollar later is worth less than a dollar now."""

def fv(amount: float, rate: float, years: float) -> float:
    """What `amount` grows to after `years` at `rate`, compounded annually."""
    return amount * (1 + rate) ** years

def pv(amount: float, rate: float, years: float) -> float:
    """What a payment of `amount`, `years` from now, is worth today."""
    # TODO(you): the inverse of fv. A payment of `amount` in `years` time is
    # worth amount / (1 + rate) ** years today, because that much invested
    # now at `rate` would grow into exactly `amount`.
    raise NotImplementedError

def tbill_price(face: float, annual_yield: float, days: int) -> float:
    """Module 1 took this formula as given. Here is where it comes from:
    the same discount, over a fraction of a year, on the money market's
    simple-interest convention of a 360-day year."""
    return face / (1 + annual_yield * days / 360)

if __name__ == "__main__":
    assert abs(pv(fv(100.0, 0.05, 3), 0.05, 3) - 100.0) < 1e-9, \
        "discounting undoes compounding exactly"
    assert abs(pv(100.0, 0.0, 7) - 100.0) < 1e-12, \
        "at a zero rate, later and now are worth the same"
    assert pv(100.0, 0.05, 1) < pv(100.0, 0.05, 0.5) < 100.0, \
        "the further away, the less it is worth today"

    # The T-bill from module 1, re-derived rather than asserted.
    bill = tbill_price(100.0, 0.04, 91)
    assert abs(bill - 100.0 / (1 + 0.04 * 91 / 360)) < 1e-12
    assert abs(bill * (1 + 0.04 * 91 / 360) - 100.0) < 1e-9, \
        "pay the discounted price now, collect the face at maturity"

    print(f"100 in one year at 5%  is worth {pv(100.0, 0.05, 1):>7.4f} today")
    print(f"100 in ten years at 5% is worth {pv(100.0, 0.05, 10):>7.4f} today")
    print(f"91-day bill at 4.00%: price {bill:.4f} per 100 face")
    print("the discount is not a fee: it is what the money could have earned "
          "in the meantime, and every price in this module is built from it")
