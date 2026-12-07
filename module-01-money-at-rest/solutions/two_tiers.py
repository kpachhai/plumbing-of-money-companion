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
    cb = world.central_bank
    tier1 = sum(cb.balance(cb.line(b)) for b in world.banks)
    tier2_res = sum(b.balance("reserves") for b in world.banks.values())
    tier2_dep = sum(sum(a.balance for a in b.accounts.values() if a.kind == "liability")
                    for b in world.banks.values())
    return {"tier1_reserve_liabilities": tier1,
            "tier2_reserve_assets": tier2_res,
            "tier2_deposits": tier2_dep}

if __name__ == "__main__":
    world = build_world()
    report = tier_report(world)
    assert report == {"tier1_reserve_liabilities": 700,
                      "tier2_reserve_assets": 700,
                      "tier2_deposits": 700}
    world.assert_world()
    print("both tiers agree line by line:", report)
