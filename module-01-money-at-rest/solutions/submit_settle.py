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
    assert p.status == "submitted"
    assert world.banks["Birch"].balance("bob") == 100
    print("submitted: a promise in motion, no ledger touched")
    try:
        world.submit(200, "Alder", "alice", "Birch", "bob")
    except LedgerError as e:
        print(f"queue-aware refusal: {e}")
    else:
        raise AssertionError("the queue must count against alice")
    assert world.settle() == 1 and p.status == "final"
    assert world.banks["Birch"].balance("bob") == 220
    world.assert_world()
    print("settled: the edits are facts on three ledgers")

if __name__ == "__main__":
    demo()
