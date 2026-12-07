"""Lesson 7: converting currency inside the payment itself."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, LedgerError

RATE = 0.92          # euros per dollar, from the pool or an RFQ quote

def build() -> Ledger:
    """One sheet, one unit of account.

    A balance sheet is denominated in a single currency; a euro balance on a
    dollar sheet is carried at its dollar value. So the ledger below counts
    dollars everywhere, and the euro figure a payee actually receives is
    reported beside it rather than posted into it.
    """
    book = Ledger("tokenised payment")
    book.open("dealer reserves", ASSET)
    book.open("payer dollars", LIABILITY)
    book.open("payee euro balance", LIABILITY)
    book.post([("dealer reserves", 1_000), ("payer dollars", 1_000)], memo="fund payer")
    return book

def pay_and_convert(book: Ledger, dollars: int, rate: float = RATE,
                    fail_midway: bool = False) -> int:
    """Debit dollars, convert, credit euros: one posting or none at all.

    Returns the euros the payee receives.
    """
    if book.balance("payer dollars") < dollars:
        raise LedgerError("REFUSED: the payer does not hold that many dollars")
    # TODO(you): if fail_midway is True, raise LedgerError BEFORE posting
    # anything at all. Otherwise move the dollars from the payer to the
    # payee's balance in ONE post call, and return the euros that buys
    # at `rate`, rounded to a whole euro.
    raise NotImplementedError

if __name__ == "__main__":
    book = build()
    euros = pay_and_convert(book, 500)
    assert euros == 460, euros
    assert book.balance("payer dollars") == 500
    assert book.balance("payee euro balance") == 500, "carried at its dollar value"
    book.assert_balanced()

    before = {name: account.balance for name, account in book.accounts.items()}
    try:
        pay_and_convert(book, 500, fail_midway=True)
    except LedgerError:
        pass
    else:
        raise AssertionError("the injected failure must abort the whole payment")
    assert all(book.balance(n) == v for n, v in before.items()), \
        "a failure between legs must leave every account exactly as it was"

    try:
        pay_and_convert(book, 10_000)
    except LedgerError:
        pass
    else:
        raise AssertionError("an unfunded payment must refuse")
    book.assert_balanced()

    print(f"payer holds {book.balance('payer dollars')} dollars; payee holds "
          f"{euros} euros, carried on the sheet at its "
          f"{book.balance('payee euro balance')} dollar value")
    print("module 3 needed a separate FX hop with its own settlement risk; here the "
          "conversion is a leg of the payment, so there is no between for risk to sit in")
