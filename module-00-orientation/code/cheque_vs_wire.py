"""The same payment as a cheque and as a wire, on one clock. Stdlib only."""

CHEQUE = [  # (hours after handover, event)
    (0,  "cheque handed over; payee holds paper, payer's balance unchanged"),
    (26, "deposited; payee's bank records 'uncollected funds'"),
    (50, "presented to payer's bank through the clearing house"),
    (74, "banks square up; the money is now final"),
]
WIRE = [
    (0.000, "instruction sent to the central bank"),
    (0.003, "both ledger edits made; final and irrevocable"),
]

def limbo_hours(timeline) -> float:
    # TODO(you): return how long the money is final for NEITHER party:
    # from the first event to the event whose text contains "final".
    raise NotImplementedError

if __name__ == "__main__":
    for t, e in CHEQUE:
        print(f"cheque +{t:>6.1f}h  {e}")
    for t, e in WIRE:
        print(f"wire   +{t:>6.3f}h  {e}")
    ch, wi = limbo_hours(CHEQUE), limbo_hours(WIRE)
    assert ch == 74 and wi == 0.003
    print(f"\nlimbo: cheque {ch:.0f} hours, wire {wi * 3600:.1f} seconds")
