"""Lesson 13: credit risk in the cash pile - a toy MMF takes a haircut."""

# Stylised allocation of one share-class's assets, per 1.00 of shares.
ALLOCATION = {
    "T-bills": 0.40,
    "repo": 0.25,
    "bank deposits": 0.20,
    "commercial paper": 0.15,
}

def share_price(values: dict) -> float:
    return float(sum(values.values()))

def apply_haircut(values: dict, sleeve: str, loss: float) -> dict:
    # TODO(you): return a NEW dict with the named sleeve reduced by `loss`
    # (a fraction of that sleeve), everything else untouched..
    raise NotImplementedError

if __name__ == "__main__":
    values = dict(ALLOCATION)
    assert abs(share_price(values) - 1.0) < 1e-12
    hit = apply_haircut(values, "bank deposits", 0.10)
    price = share_price(hit)
    assert abs(price - 0.98) < 1e-12, price
    print(f"a 10% loss on the 20% deposit sleeve: share price {price:.4f}")
    print("the fund spread the parking; the loss still reached every holder")
