"""Lesson 11: tranching - the same pool, sliced by who absorbs losses first."""
import random

POOL = 200 * 1_000.0          # 200 loans of 1,000
TRANCHES = [("junior", 0.10), ("mezzanine", 0.20), ("senior", 0.70)]

def allocate_losses(pool_loss: float) -> dict:
    """Losses eat the junior tranche first, then mezzanine, then senior."""
    # TODO(you): walk the tranches in TRANCHES order (junior first). Each
    # absorbs up to its own size (POOL * share) before the next takes any.
    # Return {tranche_name: loss absorbed}.
    raise NotImplementedError

if __name__ == "__main__":
    rng = random.Random(29)
    for label, rate in (("mild", 0.03), ("bad", 0.14), ("severe", 0.35)):
        loss = POOL * rate
        hit = allocate_losses(loss)
        assert abs(sum(hit.values()) - loss) < 1e-6, "every loss lands somewhere"
        wiped = [name for name, amount in hit.items()
                 if abs(amount - POOL * dict(TRANCHES)[name]) < 1e-6]
        print(f"{label:>7} ({rate:>4.0%} of the pool lost): " +
              "  ".join(f"{n} {v:>9,.0f}" for n, v in hit.items()) +
              (f"   wiped out: {', '.join(wiped)}" if wiped else ""))
    mild = allocate_losses(POOL * 0.03)
    assert mild["senior"] == 0 and mild["mezzanine"] == 0, \
        "a small loss never reaches the senior tranche: that is what it paid for"
    severe = allocate_losses(POOL * 0.35)
    assert severe["senior"] > 0, "a large enough loss reaches everybody"
    print("the pool never changed; only the order of who absorbs its losses did, and "
          "that order is the entire product")
