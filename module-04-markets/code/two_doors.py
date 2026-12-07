"""Lesson 1: the two doors - the same 1000 raised as equity and as debt."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, EQUITY

def build_firm(name: str) -> Ledger:
    """A firm before it raises anything: a workshop paid for by its founders."""
    firm = Ledger(name)
    firm.open("cash", ASSET)
    firm.open("workshop", ASSET)
    firm.open("bonds payable", LIABILITY)
    firm.open("shares issued", EQUITY)
    firm.post([("workshop", 400), ("shares issued", 400)], memo="founders' stake")
    return firm

def raise_capital(firm: Ledger, door: str, amount: int) -> None:
    """Raise `amount` through one of the two doors, equity or debt."""
    # TODO(you): one balanced posting per door, both raising cash:
    #   "equity" - cash up, "shares issued" up: the money is bought with
    #             a share of what is left over, and nothing is owed back;
    #   "debt"   - cash up, "bonds payable" up: the money is borrowed,
    #             and the firm owes it whatever happens.
    # Anything else raises ValueError naming the door.
    raise NotImplementedError

if __name__ == "__main__":
    by_equity = build_firm("Northwind (equity)")
    by_debt = build_firm("Northwind (debt)")
    raise_capital(by_equity, "equity", 1000)
    raise_capital(by_debt, "debt", 1000)

    for firm in (by_equity, by_debt):
        firm.assert_balanced()
        assert firm.balance("cash") == 1000, "both doors deliver the same cash"

    assert by_equity.balance("shares issued") == 1400
    assert by_equity.balance("bonds payable") == 0
    assert by_debt.balance("bonds payable") == 1000
    assert by_debt.balance("shares issued") == 400

    for firm in (by_equity, by_debt):
        t = firm.totals()
        print(f"{firm.name:22s} assets {t[ASSET]:>5} = "
              f"liabilities {t[LIABILITY]:>5} + equity {t[EQUITY]:>5}")
    print("same cash through either door; the difference is who now has a claim, "
          "and whether it is a promise or a share")
