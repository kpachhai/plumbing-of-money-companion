"""Lesson 2: a future is a binding promise about a price."""

ENTRY = 100.0
PRICES = [70.0, 85.0, 100.0, 115.0, 130.0]

def payoffs(entry: float, settle: float) -> dict:
    """What each side of one futures contract is owed at settlement."""
    # TODO(you): return {"long": ..., "short": ..., "holder": ...}.
    # The long agreed to buy at `entry` and can sell at `settle`, so it gains
    # settle - entry. The short is the mirror image. The holder simply owns
    # the asset from `entry`, which is the comparison the lesson draws.
    raise NotImplementedError

if __name__ == "__main__":
    rows = [(p, payoffs(ENTRY, p)) for p in PRICES]
    for settle, r in rows:
        print(f"settle {settle:>6.1f}  long {r['long']:>+7.1f}  short {r['short']:>+7.1f}  "
              f"holding the asset {r['holder']:>+7.1f}")
    for _, r in rows:
        assert abs(r["long"] + r["short"]) < 1e-9, "a future is zero sum between its two sides"
    assert all(abs(r["long"] - r["holder"]) < 1e-9 for _, r in rows), \
        "a long future tracks the asset exactly, without owning it"
    assert rows[0][1]["long"] == -30.0 and rows[-1][1]["long"] == 30.0
    print("a future is a promise about a price: symmetric, zero sum, and it tracks the "
          "asset without anybody holding it")
