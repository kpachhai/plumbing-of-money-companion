"""Lesson 18: the honest scorecard, measured rather than asserted."""

SPREAD_BPS = 45          # the FX spread on this corridor, in basis points
AMOUNT = 100_000.0

def relay() -> dict:
    """Module 3's correspondent chain, counted."""
    hops = ["payer's bank", "correspondent", "intermediary", "payee's bank"]
    return {"hops": len(hops), "ledger_entries": 2 * len(hops),
            "settlement_hours": 48, "reconciliations": len(hops) - 1,
            "spread_cost": AMOUNT * SPREAD_BPS / 10_000}

def tokenised() -> dict:
    """The same payment as one posting on a shared ledger."""
    # TODO(you): one hop, two ledger entries, settlement in a minute or so, and
    # nothing to reconcile because there is one record. The FX spread is
    # UNCHANGED: the same currencies, the same market, the same cost.
    raise NotImplementedError

def scorecard() -> list:
    old, new = relay(), tokenised()
    rows = []
    for key in ("settlement_hours", "ledger_entries", "reconciliations", "spread_cost"):
        change = 0.0 if old[key] == 0 else (new[key] - old[key]) / old[key]
        rows.append((key, old[key], new[key], change))
    return rows

if __name__ == "__main__":
    for name, old, new, change in scorecard():
        print(f"  {name:>18}: {old:>10,.0f} -> {new:>10,.0f}   {change:>+7.0%}")

    results = dict((name, (old, new)) for name, old, new, _ in scorecard())
    assert results["settlement_hours"][1] < results["settlement_hours"][0] / 10, \
        "settlement time collapses, and that is the real claim"
    assert results["reconciliations"][1] == 0, \
        "there is nothing to reconcile when there is one record"
    assert results["ledger_entries"][1] < results["ledger_entries"][0]
    assert results["spread_cost"][1] == results["spread_cost"][0], \
        "and the spread is identical, because nothing about the currency changed"
    print(f"the spread costs {results['spread_cost'][0]:,.0f} either way: "
          "tokenisation changed how the payment moves and did not change what "
          "the two currencies are worth to each other")
