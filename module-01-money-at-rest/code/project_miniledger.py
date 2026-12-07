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

    # TODO(you): run the day, asserting as you go:
    # 1. submit three payments (alice->bob 120, bob->carol 80, carol->alice 50)
    #    and assert NOTHING has moved yet;
    # 2. settle; assert every final balance and that total reserves are 1000;
    # 3. make Birch lend bob 250; assert deposits grew and reserves did not;
    # 4. attempt an overdraft and catch the refusal by name;
    # 5. world.assert_world() and print a closing trial-balance line per bank.
    raise NotImplementedError

if __name__ == "__main__":
    full_day()
