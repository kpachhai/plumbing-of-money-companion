"""Lesson 1: two sovereign ledgers, and the gap between them."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, LedgerError, ASSET, LIABILITY

def build_cash_ledger() -> Ledger:
    """Ledger A: tokenised dollars, exactly as module 6 built them."""
    book = Ledger("ledger A: cash")
    book.open("reserve assets", ASSET)
    for holder in ("alice", "bob"):
        book.open(holder, LIABILITY)
    book.post([("reserve assets", 1_000_000), ("alice", 600_000), ("bob", 400_000)],
              memo="issue cash tokens")
    return book

def build_bond_ledger() -> Ledger:
    """Ledger B: a tokenised bond, issued somewhere else entirely."""
    book = Ledger("ledger B: bonds")
    book.open("bonds in custody", ASSET)
    for holder in ("alice", "bob"):
        book.open(holder, LIABILITY)
    book.post([("bonds in custody", 1_000), ("alice", 200), ("bob", 800)],
              memo="issue bond tokens")
    return book

def try_single_posting(cash: Ledger, bonds: Ledger) -> str:
    """Attempt to move cash on A and bonds on B in one posting."""
    try:
        cash.post([("alice", -100_000), ("bob", 100_000),
                   ("bonds in custody", 0)], memo="both legs at once")
    except LedgerError as failure:
        return f"REFUSED: {failure}"
    return "posted, which should have been impossible"

if __name__ == "__main__":
    cash, bonds = build_cash_ledger(), build_bond_ledger()
    cash.assert_balanced(); bonds.assert_balanced()
    assert cash.balance("alice") == 600_000 and bonds.balance("bob") == 800

    outcome = try_single_posting(cash, bonds)
    assert outcome.startswith("REFUSED"), outcome
    assert cash.balance("alice") == 600_000, "the failed attempt moved nothing"
    assert bonds.balance("bob") == 800, "the failed attempt moved nothing"

    print(f"ledger A holds {cash.balance('alice') + cash.balance('bob'):,} cash tokens")
    print(f"ledger B holds {bonds.balance('alice') + bonds.balance('bob'):,} bond tokens")
    print(f"one posting across both: {outcome}")
    print("two sovereign ledgers, and no transaction can span them: that gap is the "
          "problem this module spends nineteen lessons earning the right to close")
