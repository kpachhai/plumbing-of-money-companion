"""Whose ledger does each form of money live on? Stdlib only."""

INSTANCES = [
    "banknote in your pocket",
    "your current-account deposit",
    "a bank's reserve balance",
    "an e-money balance in a payment app",
]

# TODO(you): map each instance to 1 (central bank's ledger) or 2 (a commercial
# ledger - a bank's or a private issuer's). Ask: whose LIABILITY is it?
TIER_OF = {}

if __name__ == "__main__":
    assert set(TIER_OF) == set(INSTANCES), "classify every instance"
    expected = {INSTANCES[0]: 1, INSTANCES[1]: 2, INSTANCES[2]: 1, INSTANCES[3]: 2}
    assert TIER_OF == expected, "check the liability question again"
    print("TIER 1 (the central bank's ledger):")
    for k, v in TIER_OF.items():
        if v == 1:
            print(f"   {k}")
    print("TIER 2 (commercial ledgers):")
    for k, v in TIER_OF.items():
        if v == 2:
            print(f"   {k}")
