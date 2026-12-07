"""Lesson 12: the market maker - paid to stand in the middle, until it hurts."""

HALF_SPREAD = 0.10
ROUNDS = 40

def run_regime(flow: str) -> tuple:
    """Quote both sides for `ROUNDS` and report (cash, inventory, mid, pnl).

    Balanced flow alternates buy and sell against a still mid. Informed
    flow is one-directional and the mid walks the same way, which is what
    being on the wrong side of somebody who knows more actually looks like.
    """
    mid, cash, inventory = 100.0, 0.0, 0
    for step in range(ROUNDS):
        if flow == "balanced":
            customer_buys = step % 2 == 0
            drift = 0.0
        else:
            customer_buys = True
            drift = 0.05
        # TODO(you): quote bid = mid - HALF_SPREAD and ask = mid + HALF_SPREAD.
        # If the customer buys, the maker SELLS at the ask: cash goes up by
        # the ask, inventory goes down by one. If the customer sells, the
        # maker BUYS at the bid: cash down by the bid, inventory up by one.
        raise NotImplementedError
        mid += drift
    pnl = cash + inventory * mid
    return cash, inventory, mid, pnl

if __name__ == "__main__":
    balanced = run_regime("balanced")
    informed = run_regime("informed")

    assert balanced[1] == 0, "balanced flow leaves the maker flat"
    assert abs(balanced[3] - ROUNDS * HALF_SPREAD) < 1e-9, \
        "on balanced flow the maker earns the half-spread on every fill"
    assert informed[1] == -ROUNDS, "one-way buying leaves the maker short"
    assert informed[3] < 0, "and the mid ran away from the short"

    for name, (cash, inventory, mid, pnl) in (("balanced", balanced), ("informed", informed)):
        print(f"{name:9s} flow: cash {cash:>8.2f}  inventory {inventory:>5}  "
              f"mid {mid:>7.2f}  profit {pnl:>8.2f}")
    print("the spread is not free money: it is payment for taking the other "
          "side, and it is a loss whenever the other side knows more")
