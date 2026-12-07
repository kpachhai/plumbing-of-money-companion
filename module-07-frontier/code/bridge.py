"""Lesson 12: a lock-and-mint bridge, and the vault somebody robs."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY

def build() -> tuple:
    """Ledger A holds the real asset; ledger B holds claims on it."""
    home = Ledger("ledger A: the real bond")
    home.open("bridge vault", ASSET)
    home.open("bond issued", LIABILITY)
    home.post([("bridge vault", 1_000), ("bond issued", 1_000)], memo="lock in the vault")

    away = Ledger("ledger B: wrapped bonds")
    away.open("claim on the vault", ASSET)
    away.open("wrapped holders", LIABILITY)
    away.post([("claim on the vault", 1_000), ("wrapped holders", 1_000)],
              memo="mint the wrapped copies")
    return home, away

def backing_ratio(home: Ledger, away: Ledger) -> float:
    """How much real asset stands behind each wrapped token?"""
    return home.balance("bridge vault") / away.balance("wrapped holders")

def drain(home: Ledger, amount: int) -> None:
    """Somebody takes the vault. Ledger A stays perfectly balanced."""
    # TODO(you): the thief takes `amount` out of the vault. Ledger A must still
    # balance afterwards, so write down the matching liability: the bond
    # issued against the vault is worth that much less. Post both legs.
    raise NotImplementedError

if __name__ == "__main__":
    home, away = build()
    assert backing_ratio(home, away) == 1.0
    print(f"before: vault {home.balance('bridge vault'):,}, "
          f"wrapped {away.balance('wrapped holders'):,}, "
          f"backing {backing_ratio(home, away):.2f}")

    drain(home, 900)
    home.assert_balanced()
    away.assert_balanced()
    after = backing_ratio(home, away)
    print(f"after:  vault {home.balance('bridge vault'):,}, "
          f"wrapped {away.balance('wrapped holders'):,}, "
          f"backing {after:.2f}")

    assert after == 0.1, after
    assert away.balance("wrapped holders") == 1_000, \
        "not one wrapped token was destroyed: ledger B has no idea"
    print("both ledgers balance, every posting is valid, and nine tenths of the "
          "backing is gone: a bridge does not settle an asset, it copies one and "
          "leaves the original somewhere a thief can reach")
