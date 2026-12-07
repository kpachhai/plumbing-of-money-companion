"""Lesson 1: the amplifier and the safety net - the module's workbench."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

def build_bench() -> World:
    """A clearing member and its customer, ready to post margin."""
    world = World()
    broker = world.admit(Bank("Clearing Member"))
    broker.open_deposit("fund")
    world.endow("Clearing Member", "fund", 10_000)
    return world

def post_margin(world: World, amount: int) -> None:
    """Margin leaves the customer's deposit and sits in a segregated account."""
    # TODO(you): one balanced posting on the broker's ledger. The customer's
    # deposit falls and the segregated "margin held" line rises by the same
    # amount: both are the broker's liabilities, so its assets do not move.
    raise NotImplementedError

if __name__ == "__main__":
    world = build_bench()
    broker = world.banks["Clearing Member"]
    broker.open("margin held", "liability")
    post_margin(world, 1_500)
    assert broker.balance("fund") == 8_500
    assert broker.balance("margin held") == 1_500
    world.assert_world()
    t = broker.totals()
    print(f"Clearing Member  assets {t['asset']:>6} = liabilities {t['liability']:>6} "
          f"+ equity {t['equity']:>5}")
    print("the bench is set: money can be moved into margin and the sheet still balances")
