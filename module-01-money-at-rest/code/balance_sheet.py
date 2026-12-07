"""Lesson 4: a bank is a balance sheet - one invariant, asserted always."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import Ledger, ASSET, LIABILITY, EQUITY, LedgerError

def build_bank() -> Ledger:
    """A stylised bank: reserves and loans against deposits and equity."""
    led = Ledger("Alder Bank")
    led.open("reserves", ASSET); led.open("loans", ASSET)
    led.open("deposits", LIABILITY); led.open("equity", EQUITY)
    led.post([("reserves", 200), ("loans", 800), ("deposits", 900), ("equity", 100)],
             memo="opening sheet")
    return led

def leverage(led: Ledger) -> float:
    # TODO(you): total assets divided by equity - the number that says how
    # thin the bank's own skin is under everything it holds.
    raise NotImplementedError

if __name__ == "__main__":
    bank = build_bank()
    bank.assert_balanced()
    lev = leverage(bank)
    assert abs(lev - 10.0) < 1e-9, lev
    print(f"assets 1000 on equity 100: leverage {lev:.0f}x")
    try:
        bank.post([("loans", 50), ("deposits", 40)], memo="sloppy loan")
    except LedgerError as e:
        print(f"the sheet refused: {e}")
    else:
        raise AssertionError("the ledger must reject the unbalanced loan")
