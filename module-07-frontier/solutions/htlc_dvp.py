"""Lesson 13: atomic delivery versus payment across two sovereign ledgers."""

import sys, pathlib, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, LedgerError

SECRET = b"the-preimage-only-the-buyer-knows"
DIGEST = hashlib.sha256(SECRET).hexdigest()

class Locked(Ledger):
    """A ledger that can hold a balance hostage to a secret and a deadline."""

    def __init__(self, name: str):
        super().__init__(name)
        self.locks = {}

    def lock(self, lock_id: str, holder: str, amount: int,
             digest: str, expires_at: int) -> None:
        """Move a balance into escrow, claimable only by revealing the secret."""
        if self.balance(holder) < amount:
            raise LedgerError(f"REFUSED: {holder} does not hold {amount}")
        if "escrow" not in self.accounts:
            self.open("escrow", LIABILITY)
        self.post([(holder, -amount), ("escrow", amount)], memo=f"lock {lock_id}")
        self.locks[lock_id] = {"holder": holder, "amount": amount,
                               "digest": digest, "expires_at": expires_at,
                               "settled": False}

    def claim(self, lock_id: str, beneficiary: str, secret: bytes, now: int) -> None:
        """Take the escrowed balance by proving you know the secret."""
        lock = self.locks[lock_id]
        if lock["settled"]:
            raise LedgerError("REFUSED: this lock is already settled")
        if now >= lock["expires_at"]:
            raise LedgerError("REFUSED: the deadline has passed")
        if hashlib.sha256(secret).hexdigest() != lock["digest"]:
            raise LedgerError("REFUSED: that secret does not match the lock")
        self.post([("escrow", -lock["amount"]), (beneficiary, lock["amount"])],
                  memo=f"claim {lock_id}")
        lock["settled"] = True
        self.revealed = secret

    def refund(self, lock_id: str, now: int) -> None:
        """After the deadline, the escrow goes back where it came from."""
        lock = self.locks[lock_id]
        if lock["settled"]:
            raise LedgerError("REFUSED: this lock is already settled")
        if now < lock["expires_at"]:
            raise LedgerError("REFUSED: the deadline has not passed")
        self.post([("escrow", -lock["amount"]), (lock["holder"], lock["amount"])],
                  memo=f"refund {lock_id}")
        lock["settled"] = True

def build() -> tuple:
    cash = Locked("ledger A: cash")
    cash.open("reserve assets", ASSET)
    for who in ("buyer", "seller"):
        cash.open(who, LIABILITY)
    cash.post([("reserve assets", 10_000), ("buyer", 10_000)], memo="fund the buyer")

    bonds = Locked("ledger B: bonds")
    bonds.open("bonds in custody", ASSET)
    for who in ("buyer", "seller"):
        bonds.open(who, LIABILITY)
    bonds.post([("bonds in custody", 100), ("seller", 100)], memo="fund the seller")
    return cash, bonds

def happy_path() -> tuple:
    """Both legs settle, and neither party could have taken one without the other."""
    cash, bonds = build()
    cash.lock("cash-leg", "buyer", 9_000, DIGEST, expires_at=20)
    bonds.lock("bond-leg", "seller", 90, DIGEST, expires_at=10)
    # The buyer claims the bonds, which puts the secret on ledger B in public.
    bonds.claim("bond-leg", "buyer", SECRET, now=5)
    # The seller reads it there and uses it to claim the cash on ledger A.
    cash.claim("cash-leg", "seller", SECRET, now=6)
    return cash, bonds

def timeout_path() -> tuple:
    """The buyer never reveals. Both escrows go home."""
    cash, bonds = build()
    cash.lock("cash-leg", "buyer", 9_000, DIGEST, expires_at=20)
    bonds.lock("bond-leg", "seller", 90, DIGEST, expires_at=10)
    bonds.refund("bond-leg", now=11)
    cash.refund("cash-leg", now=21)
    return cash, bonds

if __name__ == "__main__":
    cash, bonds = happy_path()
    assert cash.balance("seller") == 9_000 and cash.balance("buyer") == 1_000
    assert bonds.balance("buyer") == 90 and bonds.balance("seller") == 10
    cash.assert_balanced(); bonds.assert_balanced()
    print(f"settled: seller holds {cash.balance('seller'):,} cash, "
          f"buyer holds {bonds.balance('buyer')} bonds")

    cash, bonds = timeout_path()
    assert cash.balance("buyer") == 10_000 and bonds.balance("seller") == 100
    assert cash.balance("seller") == 0 and bonds.balance("buyer") == 0
    cash.assert_balanced(); bonds.assert_balanced()
    print("timed out: both ledgers exactly as they started, nothing half-done")

    cash, bonds = build()
    bonds.lock("bond-leg", "seller", 90, DIGEST, expires_at=10)
    try:
        bonds.claim("bond-leg", "buyer", b"a guess", now=5)
    except LedgerError:
        pass
    else:
        raise AssertionError("a wrong secret must not open the lock")
    try:
        bonds.claim("bond-leg", "buyer", SECRET, now=11)
    except LedgerError:
        pass
    else:
        raise AssertionError("a claim after the deadline must be refused")
    assert bonds.balance("buyer") == 0 and bonds.balance("escrow") == 90
    print("no bridge, no copied asset, nobody holding both sides: two conditional "
          "locks and one shared secret give a trade across two ledgers the "
          "both-or-neither guarantee module 3 could only get inside one")
