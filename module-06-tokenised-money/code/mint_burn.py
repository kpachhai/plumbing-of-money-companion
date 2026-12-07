"""Lesson 6: mint and burn - how tokens enter and leave existence."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, LedgerError

class Issuer:
    def __init__(self):
        self.book = Ledger("issuer")
        self.book.open("reserves", ASSET)
        self.holders = []

    def open_holder(self, name):
        self.book.open(name, LIABILITY)
        self.holders.append(name)

    def supply(self):
        return sum(self.book.balance(h) for h in self.holders)

    def check(self):
        assert self.supply() == self.book.balance("reserves"), "1:1 broken"

    def mint(self, holder: str, amount: int) -> None:
        """Dollars arrive, tokens are created against them."""
        # TODO(you): one balanced posting - reserves up, the holder's token
        # balance up by the same amount. Tokens are created, not moved.
        raise NotImplementedError

    def burn(self, holder: str, amount: int) -> None:
        """Tokens are destroyed, dollars go back out."""
        # TODO(you): the reverse, with a check first: refuse with LedgerError if
        # the holder does not hold that many tokens. Then reserves down and
        # the holder's balance down.
        raise NotImplementedError

FLOWS = [("mint", "desk-a", 500_000), ("mint", "desk-b", 300_000),
         ("burn", "desk-a", 120_000), ("mint", "desk-a", 40_000),
         ("burn", "desk-b", 300_000)]

if __name__ == "__main__":
    issuer = Issuer()
    for who in ("desk-a", "desk-b"):
        issuer.open_holder(who)
    for action, holder, amount in FLOWS:
        getattr(issuer, action)(holder, amount)
        issuer.check()
    assert issuer.supply() == 420_000, issuer.supply()
    assert issuer.book.balance("reserves") == 420_000
    try:
        issuer.burn("desk-b", 1)
    except LedgerError:
        pass
    else:
        raise AssertionError("burning tokens nobody holds must be refused")
    print(f"after {len(FLOWS)} institutional flows: supply {issuer.supply():,}, "
          f"reserves {issuer.book.balance('reserves'):,}")
    print("supply is not a policy but a consequence: it is exactly what the market "
          "asked for, one mint and one burn at a time")
