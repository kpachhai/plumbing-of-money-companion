"""Lesson 7: settlement - submit is a promise, settle makes it a fact."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank, LedgerError

def demo() -> None:
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.endow("Alder", "alice", 300)
    world.endow("Birch", "bob", 100)

    p = world.submit(120, "Alder", "alice", "Birch", "bob")
    # TODO(you): prove the phase gap, four assertions:
    # 1. after submit, p.status is "submitted" and bob's balance is UNCHANGED;
    # 2. a second submit that overdraws alice (say 200) raises LedgerError
    #    even though her BALANCE alone could cover it - the queue counts;
    # 3. world.settle() returns 1 and p.status becomes "final";
    # 4. bob now holds 220 and world.assert_world() stays quiet.
    # Print one line per phase as you go.
    raise NotImplementedError

if __name__ == "__main__":
    demo()
