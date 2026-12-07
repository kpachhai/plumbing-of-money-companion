"""Lesson 9: the ETF machine, and the one change that makes it dangerous."""

def creation_redemption(price: float, nav: float, floating: bool) -> tuple:
    """One authorised-participant step. Returns (new price, action)."""
    gap = nav - price
    action = "create" if gap < 0 else "redeem" if gap > 0 else "wait"
    return price + gap * 0.4, action

def converge(start_price: float, nav: float, floating: bool, rounds: int = 12) -> list:
    price, path = start_price, [start_price]
    for _ in range(rounds):
        price, _action = creation_redemption(price, nav, floating)
        path.append(price)
    return path

if __name__ == "__main__":
    etf = converge(102.0, 100.0, floating=True)
    coin = converge(0.97, 1.0, floating=False)
    assert abs(etf[-1] - 100.0) < 0.05, "the ETF's price converges on its NAV"
    assert abs(coin[-1] - 1.0) < 0.005, "the stablecoin's price converges on par"
    # The difference is not the machine but the promise it converges to.
    drifted_nav = converge(102.0, 96.0, floating=True)
    assert abs(drifted_nav[-1] - 96.0) < 0.05, \
        "an ETF simply tracks its NAV down: that is routine, not a crisis"
    print(f"ETF     102.00 -> {etf[-1]:.2f} against a NAV of 100.00")
    print(f"ETF     102.00 -> {drifted_nav[-1]:.2f} when the NAV itself falls to 96.00")
    print(f"token     0.97 -> {coin[-1]:.4f} against a fixed promise of 1.0000")
    print("the same creation and redemption machine: an ETF tracking a floating NAV is "
          "doing its job, and a token missing a fixed one is a crisis")
