"""Lesson 5: reading an attestation - not all reserves are equally ready."""

# A synthetic attestation: what the reserves are, and how fast each converts.
ATTESTATION = [
    ("overnight repo",          32_000, 0),
    ("T-bills under 30 days",   48_000, 1),
    ("T-bills 30 to 90 days",   12_000, 2),
    ("bank deposits",            5_000, 0),
    ("corporate paper",          3_000, 5),
]

def liquidity_ladder(rows: list) -> dict:
    """What fraction of reserves can be turned into cash within N days?"""
    # TODO(you): for each distinct settlement horizon in the rows, compute the
    # cumulative fraction of total reserves available by then. Return
    # {days: fraction}, including every horizon that appears.
    raise NotImplementedError

if __name__ == "__main__":
    ladder = liquidity_ladder(ATTESTATION)
    total = sum(amount for _, amount, _ in ATTESTATION)
    for days in sorted(ladder):
        print(f"within {days} day(s): {ladder[days]:>6.1%} of reserves")
    assert abs(ladder[max(ladder)] - 1.0) < 1e-9, "everything converts eventually"
    assert ladder[0] < ladder[1] < 1.0, "the ladder must be increasing"
    same_day = ladder[0]
    assert same_day < 0.5, "less than half of this book is available the same day"
    print(f"total reserves {total:,}; same-day availability {same_day:.1%}")
    print("fully reserved and instantly redeemable are different claims: the ladder "
          "is what turns the first into a statement about the second")
