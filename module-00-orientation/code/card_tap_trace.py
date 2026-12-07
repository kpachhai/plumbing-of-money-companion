"""Replay one card tap as the chain of messages and ledger edits it really is.

Run it, read the trace, then answer the question at the bottom. Stdlib only.
"""

HOPS = [
    ("cardholder taps",       "nothing moves; the terminal sends an authorisation request"),
    ("acquirer",              "the shop's bank records a pending receivable in its books"),
    ("card network",          "routes the request onward; keeps a log, holds no money"),
    ("issuer",                "your bank places a hold on your account: a ledger edit"),
    ("clearing, that night",  "the network totals the day's taps between the banks"),
    ("squaring up, next day", "the banks' own balances move at the central bank"),
]

def replay():
    for i, (where, what) in enumerate(HOPS, 1):
        print(f"{i}. {where:22s} {what}")

# TODO(you): after reading the trace, set this to the number of DISTINCT
# ledgers of MONEY that changed. A log of messages is not a ledger of money.
LEDGERS_TOUCHED = None

if __name__ == "__main__":
    replay()
    assert LEDGERS_TOUCHED == 3, "count again: issuer's books, acquirer's books, central bank's books"
    print(f"\nledgers of money touched: {LEDGERS_TOUCHED}")
