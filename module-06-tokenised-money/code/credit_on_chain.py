"""Lesson 13: putting credit on-chain - two ends of one spectrum."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY

def receipt_tier(payment_day: int, report_day: int) -> int:
    """A receipt token: the chain learns when the servicer says so."""
    return 0 if payment_day > report_day else payment_day

def on_chain_tier(payment_day: int) -> int:
    """A contract that receives the payment itself: it knows immediately."""
    return payment_day

def reconciliation_gap(payment_day: int, report_day: int) -> int:
    """Days during which the chain's view and the world's view disagree."""
    # TODO(you): the on-chain tier knows on the payment day; the receipt tier
    # knows only when the servicer reports. Return the number of days between
    # them, which is zero when the report is not late.
    raise NotImplementedError

if __name__ == "__main__":
    prompt = reconciliation_gap(payment_day=5, report_day=5)
    late = reconciliation_gap(payment_day=5, report_day=12)
    assert prompt == 0, "a same-day report leaves no gap"
    assert late == 7, late
    book = Ledger("credit pool")
    book.open("loans", ASSET); book.open("noteholders", LIABILITY)
    book.post([("loans", 1_000), ("noteholders", 1_000)], memo="pool")
    book.post([("loans", -100), ("noteholders", -100)], memo="borrower repays")
    book.assert_balanced()
    print(f"payment on day 5, reported on day 5: gap {prompt} days")
    print(f"payment on day 5, reported on day 12: gap {late} days")
    print("the further the money is from the chain, the longer the chain can be wrong: "
          "smart contracts remove the reporting lag and not the borrower's bank transfer")
