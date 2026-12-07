"""Lesson 10: the central bank's levers - QE and QT as ordinary postings."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, ASSET

def qe_purchase(world: World, bank_name: str, amount: int) -> None:
    """The central bank buys bonds from a bank: bonds swap for reserves."""
    # TODO(you): two postings, mirror images of qt_sale below:
    # the bank swaps bonds for reserves; the central bank grows both sides
    # (assets up, the bank's reserve line up). End with world.assert_world().
    raise NotImplementedError

def qt_sale(world: World, bank_name: str, amount: int) -> None:
    """The reverse posting, leg for leg."""
    bank = world.banks[bank_name]
    cb = world.central_bank
    bank.post([("bonds", amount), ("reserves", -amount)], memo="QT")
    cb.post([("assets", -amount), (cb.line(bank_name), -amount)], memo="QT")
    world.assert_world()

if __name__ == "__main__":
    world = World()
    alder = world.admit(Bank("Alder"))
    alder.open("bonds", ASSET)
    alder.open_deposit("carol")
    world.endow("Alder", "carol", 100)
    alder.accounts["bonds"].balance += 300
    alder.accounts["equity"].balance += 300  # stylised opening bond book
    alder.assert_balanced()

    r0 = world.total_reserves()
    qe_purchase(world, "Alder", 200)
    assert world.total_reserves() == r0 + 200, "QE minted reserves"
    assert alder.balance("bonds") == 100
    qt_sale(world, "Alder", 200)
    assert world.total_reserves() == r0, "QT destroyed exactly what QE minted"
    world.assert_world()
    print("reserves rose and fell exactly with the bond leg; the levers are postings")
