"""Lesson 10: asset servicing - the waterfall that splits every payment."""
import random

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, EQUITY

SERVICING_FEE = 0.005      # of collections, taken first
INTEREST_DUE = 4_000.0     # owed to investors this month
def collect(seed: int = 23) -> float:
    """One month's collections from a pool with some late payers."""
    rng = random.Random(seed)
    return sum(rng.choice([0.0, 1.0, 1.0, 1.0]) * rng.uniform(900, 1100)
               for _ in range(100))

def waterfall(collections: float) -> dict:
    """Split collections in strict order: fee, then interest, then principal."""
    # TODO(you): strict priority, each level taking what it is owed before the
    # next sees anything:
    #   fee       = collections * SERVICING_FEE
    #   interest  = min(INTEREST_DUE, what is left after the fee)
    #   principal = whatever remains, which may be zero
    # Return the three under those keys.
    raise NotImplementedError

if __name__ == "__main__":
    collections = collect()
    split = waterfall(collections)
    assert abs(sum(split.values()) - collections) < 1e-9, \
        "a waterfall allocates every penny it receives, and never more"
    assert split["fee"] > 0 and split["interest"] > 0
    assert split["fee"] == collections * SERVICING_FEE, "the servicer is paid first"

    book = Ledger("securitisation trust")
    for name, kind in (("cash", ASSET), ("investor interest", LIABILITY),
                       ("investor principal", LIABILITY), ("servicer fee", EQUITY)):
        book.open(name, kind)
    book.post([("cash", int(collections)), ("servicer fee", int(split["fee"])),
               ("investor interest", int(split["interest"])),
               ("investor principal", int(collections) - int(split["fee"]) - int(split["interest"]))],
              memo="monthly waterfall")
    book.assert_balanced()
    for name, amount in split.items():
        print(f"{name:>18}: {amount:>10,.2f}")
    print(f"collections {collections:,.2f} allocated in strict order; the trust's sheet "
          f"balances after posting every split")
