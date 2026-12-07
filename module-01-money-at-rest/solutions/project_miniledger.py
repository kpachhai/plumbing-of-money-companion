"""Project: miniledger v1, proven end to end.

Your six stages (lessons 2-7) are the library; the repo ships the
assembled reference at the root as miniledger/. This script drives the
reference through one full day and every rule this module taught. Diff
your stage files against miniledger/ledger.py when it is green - after,
not before.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, LedgerError

def full_day() -> None:
    world = World()
    for name in ("Alder", "Birch", "Cedar"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.banks["Cedar"].open_deposit("carol")
    world.endow("Alder", "alice", 500)
    world.endow("Birch", "bob", 300)
    world.endow("Cedar", "carol", 200)

    world.submit(120, "Alder", "alice", "Birch", "bob")
    world.submit(80, "Birch", "bob", "Cedar", "carol")
    world.submit(50, "Cedar", "carol", "Alder", "alice")
    assert world.banks["Birch"].balance("bob") == 300, "nothing moves before settle"
    assert world.settle() == 3
    assert world.banks["Alder"].balance("alice") == 430
    assert world.banks["Birch"].balance("bob") == 340
    assert world.banks["Cedar"].balance("carol") == 230
    assert world.total_reserves() == 1000, "reserves conserved across the day"
    birch = world.banks["Birch"]
    r = birch.balance("reserves")
    birch.lend("bob", 250)
    assert birch.balance("bob") == 590 and birch.balance("reserves") == r
    try:
        world.submit(10_000, "Alder", "alice", "Birch", "bob")
    except LedgerError as e:
        assert "REFUSED" in str(e)
        print(f"refusal, as promised: {e}")
    else:
        raise AssertionError("the overdraft must refuse")
    world.assert_world()
    for bank in world.banks.values():
        t = bank.totals()
        print(f"{bank.name:8s} assets {t['asset']:>5} = "
              f"liabilities {t['liability']:>5} + equity {t['equity']:>5}")
    print("miniledger v1 proven: postings, tiers, refusal, loans, conservation")

if __name__ == "__main__":
    full_day()
