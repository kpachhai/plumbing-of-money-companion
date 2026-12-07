"""Lesson 5: the two tiers in code - and the mirror that ties them."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank, LedgerError

def build_world() -> World:
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.endow("Alder", "alice", 500)
    world.endow("Birch", "bob", 200)
    return world

def tier_report(world: World) -> dict:
    # TODO(you): return the three totals that must agree: the central bank's
    # reserve liabilities, the banks' summed reserve assets, and the banks'
    # summed customer deposits (equal here because every unit was endowed).
    raise NotImplementedError

if __name__ == "__main__":
    world = build_world()
    report = tier_report(world)
    assert report == {"tier1_reserve_liabilities": 700,
                      "tier2_reserve_assets": 700,
                      "tier2_deposits": 700}
    world.assert_world()
    print("both tiers agree line by line:", report)
