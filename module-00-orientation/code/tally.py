"""A tally stick in code: one record, two halves, tamper-evident."""
import hashlib

def split_tally(record: str):
    """Split one debt record into two matching halves (stock and foil)."""
    digest = hashlib.sha256(record.encode()).hexdigest()
    return (
        {"text": record, "notch": digest[:16]},   # stock: the creditor keeps it
        {"text": record, "notch": digest[16:32]}, # foil: the debtor keeps it
    )

def verify(stock, foil) -> bool:
    # TODO(you): the halves verify only when untampered. Recompute the digest
    # from each half's text; both texts must agree and both notches must match
    # their slice of that digest. Return True/False, no exceptions.
    raise NotImplementedError

if __name__ == "__main__":
    stock, foil = split_tally("Aelfric owes the Crown 9 shillings, Michaelmas 1210")
    assert verify(stock, foil), "an untouched tally must verify"
    doctored = dict(foil, text="Aelfric owes the Crown 900 shillings, Michaelmas 1210")
    assert not verify(stock, doctored), "a doctored amount must fail"
    chipped = dict(foil, notch="0" * 16)
    assert not verify(stock, chipped), "a re-cut notch must fail"
    print("tally verified; both tampering attempts caught")
