"""Your first payment across a toy two-tier ledger.

Run it as-is: Alice pays Bob 100 inside one bank - two edits, one ledger.
Then do the project: move Bob's account to a second bank so the same payment
must cross the central bank tier, and keep every assertion green.
"""

LEDGERS = {
    "central bank": {"First National reserves": 800, "Second City reserves": 200},
    "First National": {"alice": 500},
    "Second City": {"bob": 200},
}

def snapshot() -> dict:
    return {bank: dict(accounts) for bank, accounts in LEDGERS.items()}

def tier_totals() -> tuple:
    reserves = sum(LEDGERS["central bank"].values())
    deposits = sum(sum(a.values()) for b, a in LEDGERS.items() if b != "central bank")
    return reserves, deposits

def pay(amount: int, payer_bank: str, payer: str, payee_bank: str, payee: str) -> None:
    LEDGERS[payer_bank][payer] -= amount
    LEDGERS[payee_bank][payee] += amount
    if payer_bank != payee_bank:
        LEDGERS["central bank"][f"{payer_bank} reserves"] -= amount
        LEDGERS["central bank"][f"{payee_bank} reserves"] += amount

def trace(label: str, before: dict) -> None:
    print(f"\n== {label}")
    for bank, accounts in LEDGERS.items():
        for name, balance in accounts.items():
            was = before[bank].get(name, 0)
            mark = "  <- changed" if balance != was else ""
            print(f"  {bank:14s} {name:24s} {was:>6} -> {balance:>6}{mark}")

if __name__ == "__main__":
    reserves_before, deposits_before = tier_totals()
    before = snapshot()
    pay(100, "First National", "alice", "Second City", "bob")
    trace("alice pays bob 100, across banks", before)
    reserves_after, deposits_after = tier_totals()
    assert reserves_after == reserves_before, "tier 1 total must be conserved"
    assert deposits_after == deposits_before, "tier 2 total must be conserved"
    print("\nconservation holds on both tiers; the payment crossed the central bank")
