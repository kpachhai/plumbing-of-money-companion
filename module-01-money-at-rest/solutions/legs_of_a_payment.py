"""Lesson 8: an interbank payment, leg by leg, narrated by the ledger."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

def narrate(world: World, amount: int) -> list:
    """Settle one cross-bank payment and return the legs as printable rows."""
    ledgers = [world.banks["Alder"], world.banks["Birch"], world.central_bank]
    before = {(led.name, name): acc.balance
              for led in ledgers for name, acc in led.accounts.items()}
    world.submit(amount, "Alder", "alice", "Birch", "bob")
    world.settle()
    rows = []
    for led in ledgers:
        for name, acc in led.accounts.items():
            delta = acc.balance - before[(led.name, name)]
            if delta:
                rows.append(f"{led.name:14s} {name:22s} {delta:+d}")
    return rows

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
