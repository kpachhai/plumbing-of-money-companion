"""Lesson 9: loans create deposits - and what limits them."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, EQUITY

def capital_ratio(bank: Bank) -> float:
    """Equity over loans: the thin slice of own skin under the lending."""
    # TODO(you): equity divided by loans, from the bank's own accounts.
    raise NotImplementedError

if __name__ == "__main__":
    world = World()
    alder = world.admit(Bank("Alder"))
    alder.open_deposit("carol")
    world.endow("Alder", "carol", 100)
    # The endowment funded equity nothing; give the bank some skin first.
    alder.post([("reserves", 0), ("equity", 0)], memo="noop keeps the linter honest")
    alder.accounts["equity"].balance += 50
    alder.accounts["loans"].balance += 50  # stylised: prior lending funded by equity
    alder.assert_balanced()

    deposits_before = alder.balance("carol")
    reserves_before = alder.balance("reserves")
    alder.lend("carol", 400)
    assert alder.balance("carol") == deposits_before + 400, "the deposit appeared"
    assert alder.balance("reserves") == reserves_before, "no reserves moved"
    ratio = capital_ratio(alder)
    print(f"loans 450 on equity 50: capital ratio {ratio:.1%}")
    assert abs(ratio - 50 / 450) < 1e-9
    print("the loan minted its own deposit; the limit is capital, not a vault")
