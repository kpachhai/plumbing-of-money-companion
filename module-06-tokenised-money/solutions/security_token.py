"""Lesson 15: a regulated security, issued natively, with the rules in the path."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, LedgerError

WHITELIST = {"fund-a", "fund-b", "custodian"}

class SecurityToken:
    def __init__(self):
        self.book = Ledger("security token")
        self.book.open("issuer capital", ASSET)
        for holder in WHITELIST | {"unknown-wallet"}:
            self.book.open(holder, LIABILITY)
        self.book.post([("issuer capital", 1_000), ("fund-a", 1_000)], memo="issue")

    def transfer(self, sender: str, receiver: str, amount: int) -> None:
        """Every transfer passes the rule before it passes the ledger."""
        if sender not in WHITELIST or receiver not in WHITELIST:
            raise LedgerError(f"REFUSED: {receiver} is not on the whitelist")
        if self.book.balance(sender) < amount:
            raise LedgerError(f"REFUSED: {sender} holds {self.book.balance(sender)}")
        self.book.post([(sender, -amount), (receiver, amount)], memo="transfer")

def settle_dvp(security: SecurityToken, cash: Ledger,
               buyer: str, seller: str, units: int, price: int) -> None:
    """Both legs or neither: module 3's rule, applied on one ledger."""
    total = units * price
    if cash.balance(buyer) < total:
        raise LedgerError("REFUSED: the buyer cannot fund the cash leg")
    if security.book.balance(seller) < units:
        raise LedgerError("REFUSED: the seller does not hold the units")
    cash.post([(buyer, -total), (seller, total)], memo="cash leg")
    security.transfer(seller, buyer, units)

if __name__ == "__main__":
    token = SecurityToken()
    cash = Ledger("cash tokens")
    cash.open("reserves", ASSET)
    for holder in ("fund-a", "fund-b"):
        cash.open(holder, LIABILITY)
    cash.post([("reserves", 900), ("fund-b", 900)], memo="cash")

    try:
        token.transfer("fund-a", "unknown-wallet", 10)
    except LedgerError:
        pass
    else:
        raise AssertionError("a transfer to a wallet outside the whitelist must refuse")

    settle_dvp(token, cash, buyer="fund-b", seller="fund-a", units=100, price=9)
    assert token.book.balance("fund-b") == 100 and cash.balance("fund-b") == 0
    assert token.book.balance("fund-a") == 900 and cash.balance("fund-a") == 900
    token.book.assert_balanced(); cash.assert_balanced()

    cash_before = dict((n, a.balance) for n, a in cash.accounts.items())
    try:
        settle_dvp(token, cash, buyer="fund-b", seller="fund-a", units=100, price=9)
    except LedgerError:
        pass
    else:
        raise AssertionError("an unfundable purchase must refuse")
    assert all(cash.balance(n) == v for n, v in cash_before.items()), \
        "a refused settlement must leave both legs untouched"
    print("whitelist enforced in the transfer path; purchase settled as atomic DvP; "
          "an unfundable second purchase changed nothing at all")
