"""Lesson 2: a tokenised dollar - one token, one dollar, always."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, EQUITY, LedgerError

class Issuer:
    """Tokens are the issuer's liabilities; reserves are its assets."""

    def __init__(self):
        self.book = Ledger("issuer")
        self.book.open("reserves", ASSET)
        self.book.open("equity", EQUITY)
        self.holders = []

    def open_holder(self, name: str) -> None:
        self.book.open(name, LIABILITY)
        self.holders.append(name)

    def supply(self) -> int:
        return sum(self.book.balance(h) for h in self.holders)

    def assert_backed(self) -> None:
        # TODO(you): the whole promise in one check. Total tokens outstanding must
        # equal the reserves held. Raise LedgerError naming both numbers when
        # they disagree. Note this is NOT the balance-sheet check: equity can
        # absorb a gap and leave the sheet balanced while the backing is broken.
        raise NotImplementedError

    def issue(self, holder: str, amount: int) -> None:
        self.book.post([("reserves", amount), (holder, amount)], memo="issue")
        self.assert_backed()

    def transfer(self, sender: str, receiver: str, amount: int) -> None:
        if self.book.balance(sender) < amount:
            raise LedgerError("REFUSED: insufficient token balance")
        self.book.post([(sender, -amount), (receiver, amount)], memo="transfer")
        self.assert_backed()

if __name__ == "__main__":
    issuer = Issuer()
    for who in ("treasury desk", "alice", "bob"):
        issuer.open_holder(who)
    issuer.issue("treasury desk", 1_000_000)
    issuer.transfer("treasury desk", "alice", 250_000)
    issuer.transfer("alice", "bob", 90_000)
    assert issuer.supply() == 1_000_000, "transfers move tokens, they do not create them"
    assert issuer.book.balance("reserves") == 1_000_000
    issuer.assert_backed()

    # Mint a token with no dollar behind it. Balance the sheet with equity so
    # the ledger's own check stays quiet: only the backing check can object.
    issuer.book.accounts["alice"].balance += 1
    issuer.book.accounts["equity"].balance -= 1
    issuer.book.assert_balanced()
    try:
        issuer.assert_backed()
    except LedgerError:
        pass
    else:
        raise AssertionError("a token minted without a dollar behind it must be caught")
    issuer.book.accounts["alice"].balance -= 1
    issuer.book.accounts["equity"].balance += 1

    print(f"supply {issuer.supply():,} tokens, reserves {issuer.book.balance('reserves'):,}")
    print("one token, one dollar: the promise is an invariant of its own, and a balanced "
          "balance sheet is not the same check")
