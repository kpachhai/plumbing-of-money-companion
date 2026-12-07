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
    if stock["text"] != foil["text"]:
        return False
    digest = hashlib.sha256(stock["text"].encode()).hexdigest()
    return stock["notch"] == digest[:16] and foil["notch"] == digest[16:32]

if __name__ == "__main__":
    stock, foil = split_tally("Aelfric owes the Crown 9 shillings, Michaelmas 1210")
    assert verify(stock, foil), "an untouched tally must verify"
    doctored = dict(foil, text="Aelfric owes the Crown 900 shillings, Michaelmas 1210")
    assert not verify(stock, doctored), "a doctored amount must fail"
    chipped = dict(foil, notch="0" * 16)
    assert not verify(stock, chipped), "a re-cut notch must fail"
    print("tally verified; both tampering attempts caught")
