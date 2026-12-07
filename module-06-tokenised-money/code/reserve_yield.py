"""Lesson 4: the reserve yield model - who pockets the interest."""

SUPPLIES = [1_000_000_000, 10_000_000_000, 100_000_000_000]
RATES = [0.0025, 0.02, 0.05]
OPERATING_COST = 40_000_000   # stylised annual cost of running the issuer

def annual_take(supply: float, short_rate: float, cost: float = OPERATING_COST) -> float:
    """The issuer earns the rate on the reserves and pays holders nothing."""
    # TODO(you): the issuer holds `supply` of reserves earning `short_rate`,
    # pays token holders no interest at all, and runs up `cost` a year in
    # operations. Return what it keeps, which may be negative.
    raise NotImplementedError

if __name__ == "__main__":
    print(f"{'supply':>16}  " + "  ".join(f"{r:>10.2%}" for r in RATES))
    for supply in SUPPLIES:
        row = [annual_take(supply, r) for r in RATES]
        print(f"{supply:>16,}  " + "  ".join(f"{v/1e6:>9,.0f}m" for v in row))
    assert annual_take(1e11, 0.05) > annual_take(1e11, 0.0025), "rates matter enormously"
    assert annual_take(1e9, 0.0025) < 0, "at near-zero rates a small issuer loses money"
    assert abs(annual_take(1e11, 0.05) - (0.05 * 1e11 - OPERATING_COST)) < 1e-6
    print("the holder gets a dollar that pays nothing; the issuer gets the interest on "
          "a dollar it did not have to earn - which is the entire business model")
