"""Lesson 10: a claim on one bank, or a claim on segregated reserves."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, EQUITY

def bank_fails_recovery() -> float:
    """A tokenised deposit is the bank's IOU: it fails with the bank."""
    bank = Ledger("Alder Bank")
    bank.open("loans", ASSET); bank.open("reserves", ASSET)
    bank.open("tokenised deposits", LIABILITY); bank.open("equity", EQUITY)
    # A bank whose loan book has gone bad: assets no longer cover deposits.
    bank.post([("loans", 700), ("reserves", 100),
               ("tokenised deposits", 1_000), ("equity", -200)], memo="a failed bank")
    # TODO(you): a depositor's recovery is what the bank's assets can cover of
    # what it owes: total assets divided by total liabilities. Return it.
    raise NotImplementedError

def issuer_fails_recovery() -> float:
    """A stablecoin's reserves are segregated: the issuer's business failing
    does not touch them, which is lesson 3's cage doing its work."""
    return 1.0

if __name__ == "__main__":
    deposit = bank_fails_recovery()
    coin = issuer_fails_recovery()
    assert abs(deposit - 0.8) < 1e-9, deposit
    assert coin == 1.0
    print(f"tokenised deposit, issuing bank fails: {deposit:.2f} per unit")
    print(f"stablecoin, issuer's business fails:   {coin:.2f} per unit")
    print("both are tokens on a shared ledger and they are not the same instrument: "
          "one is a claim on a bank's whole balance sheet, the other on a ring-fenced pile")
