"""Lesson 8: an interbank payment, leg by leg, narrated by the ledger."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

def narrate(world: World, amount: int) -> list:
    """Settle one cross-bank payment and return the legs as printable rows."""
    # TODO(you): snapshot every balance, submit alice -> bob for `amount`,
    # settle, then diff the snapshots into rows like
    # "Alder           alice        -100" - one row per changed line,
    # ordered: payer deposit, payer reserves, payee reserves, payee deposit
    # is fine too; what matters is four rows and correct signs.
    raise NotImplementedError

if __name__ == "__main__":
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.endow("Alder", "alice", 500)
    world.endow("Birch", "bob", 200)
    legs = narrate(world, 100)
    for row in legs:
        print(row)
    assert len(legs) == 6, ("six changed lines: module 0's four edits, plus "
                            "each bank's own mirror of its reserve line")
    assert world.total_reserves() == 700
    print("the same four edits, seen as six lines once each bank mirrors its reserves")
