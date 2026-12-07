"""Lesson 1: two tiers of ledgers, or one shared list."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, Ledger, ASSET, LIABILITY

def two_tier_hops() -> int:
    """A cross-bank payment on the two-tier map: how many ledgers change?"""
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.endow("Alder", "alice", 500)
    world.endow("Birch", "bob", 100)
    before = {(b, n): a.balance for b, bank in world.banks.items()
              for n, a in bank.accounts.items()}
    before.update({("central bank", n): a.balance
                   for n, a in world.central_bank.accounts.items()})
    world.submit(100, "Alder", "alice", "Birch", "bob")
    world.settle()
    after = {(b, n): a.balance for b, bank in world.banks.items()
             for n, a in bank.accounts.items()}
    after.update({("central bank", n): a.balance
                  for n, a in world.central_bank.accounts.items()})
    return sum(1 for k in before if before[k] != after[k])

def shared_ledger_hops() -> int:
    """The same payment on one shared list: how many lines change?"""
    chain = Ledger("shared ledger")
    chain.open("reserves backing tokens", ASSET)
    chain.open("alice", LIABILITY)
    chain.open("bob", LIABILITY)
    chain.post([("reserves backing tokens", 600), ("alice", 500), ("bob", 100)],
               memo="opening balances")
    before = {n: a.balance for n, a in chain.accounts.items()}
    chain.post([("alice", -100), ("bob", 100)], memo="alice pays bob")
    after = {n: a.balance for n, a in chain.accounts.items()}
    return sum(1 for n in before if before[n] != after[n])

if __name__ == "__main__":
    two_tier = two_tier_hops()
    shared = shared_ledger_hops()
    assert two_tier == 6, f"module 1 counted six changed lines, got {two_tier}"
    assert shared == 2, f"one list, two entries, got {shared}"
    print(f"two-tier map: {two_tier} ledger lines change across three institutions")
    print(f"shared ledger: {shared} lines change, on one list with no tiers")
    print("the claim of this module in one number: the same payment, six lines or two, "
          "depending on whether the payer and payee keep accounts in the same place")
