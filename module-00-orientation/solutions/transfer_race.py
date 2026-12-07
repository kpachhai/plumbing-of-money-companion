"""Count the failure windows in a relayed versus a fused transfer."""

def relay_transfer(message_arrives: bool, settlement_runs: bool):
    """Returns (outcome, stranded) - stranded=True if one leg ran without the other."""
    if not message_arrives:
        return "nothing happened", False
    if not settlement_runs:
        return "message delivered, money never moved", True
    return "delivered and settled", False

def fused_transfer(ledger_accepts: bool):
    if not ledger_accepts:
        return "nothing happened", False
    return "delivered and settled in one edit", False

if __name__ == "__main__":
    relay_stranded = sum(
        stranded
        for m in (True, False)
        for s in (True, False)
        for _, stranded in [relay_transfer(m, s)]
    )
    fused_stranded = sum(
        stranded for ok in (True, False) for _, stranded in [fused_transfer(ok)]
    )
    print(f"relay: {relay_stranded} stranded state(s) out of 4 fault combinations")
    print(f"fused: {fused_stranded} stranded state(s) out of 2 fault combinations")
    assert relay_stranded == 1 and fused_stranded == 0
