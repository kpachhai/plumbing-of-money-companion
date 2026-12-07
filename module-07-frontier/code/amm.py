"""Lesson 2: an automated market maker is a formula over two balances."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY

FEE = 0.0                       # lesson 3 turns this on
# Token base units, not whole bonds. Real tokens carry many decimals for the
# same reason: at coarse units, integer rounding on a small trade costs more
# than the price impact the lesson is trying to show.
START_CASH, START_BONDS = 100_000_000, 1_000_000

class Pool:
    """Two token balances and one invariant: their product does not fall."""

    def __init__(self, cash: int = START_CASH, bonds: int = START_BONDS):
        self.book = Ledger("pool")
        self.book.open("pooled cash", ASSET)
        self.book.open("pooled bonds", ASSET)
        self.book.open("liquidity providers", LIABILITY)
        self.book.post([("pooled cash", cash), ("pooled bonds", bonds),
                        ("liquidity providers", cash + bonds)], memo="fund the pool")

    @property
    def cash(self) -> int:
        return self.book.balance("pooled cash")

    @property
    def bonds(self) -> int:
        return self.book.balance("pooled bonds")

    def k(self) -> int:
        return self.cash * self.bonds

    def spot(self) -> float:
        """Cash per bond, at the margin, before any trade moves it."""
        return self.cash / self.bonds

    def quote_buy_bonds(self, cash_in: int) -> int:
        """How many bonds does `cash_in` buy? Whole tokens only."""
        # TODO(you): the product of the two balances must not fall. After the
        # trade the pool holds (cash + cash_in), so it may hold at least
        # k / (cash + cash_in) bonds. Return the whole tokens it can release,
        # rounding DOWN so the invariant is never broken by rounding.
        raise NotImplementedError

    def buy_bonds(self, cash_in: int) -> int:
        bonds_out = self.quote_buy_bonds(cash_in)
        self.book.post([("pooled cash", cash_in), ("pooled bonds", -bonds_out),
                        ("liquidity providers", cash_in - bonds_out)], memo="swap")
        return bonds_out

if __name__ == "__main__":
    ladder = [100_000, 1_000_000, 5_000_000, 20_000_000, 50_000_000]
    spot = Pool().spot()
    print(f"spot price before any trade: {spot:.2f} cash per bond")
    rows = []
    for size in ladder:
        pool = Pool()
        bonds_out = pool.buy_bonds(size)
        executed = size / bonds_out
        rows.append((size, bonds_out, executed, executed / spot - 1))
        print(f"  buy with {size:>10,}: {bonds_out:>7,} units at {executed:>7.2f} "
              f"({(executed / spot - 1):>6.2%} worse than spot)")

    assert all(rows[i][3] < rows[i + 1][3] for i in range(len(rows) - 1)), \
        "a bigger trade must get a worse price: that is the whole mechanism"
    assert rows[0][3] < 0.005, "a small trade should barely move the price"
    assert rows[-1][3] > 0.4, "a trade half the pool's size should hurt a lot"
    pool = Pool()
    before = pool.k()
    pool.buy_bonds(50_000)
    assert pool.k() >= before, "the invariant may rise on fees, never fall"
    print("nobody quoted any of those prices: they are what the formula says when "
          "your own trade moves the balances it is computed from")
