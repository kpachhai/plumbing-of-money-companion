"""Lesson 15: collateral that moves at the speed of a message."""

OVERNIGHT_RATE = 0.04            # annual
PRINCIPAL = 1_000_000.0

def repo_interest(principal: float, hours: float, rate: float = OVERNIGHT_RATE) -> float:
    """Interest for a term measured in hours rather than nights."""
    # TODO(you): a year is 365 * 24 hours. Charge the annual rate for the
    # fraction of a year the money is actually borrowed.
    raise NotImplementedError

def margin_call(position_value: float, collateral_value: float,
                requirement: float = 0.10) -> float:
    """How much more collateral is needed right now? Zero if none."""
    return max(0.0, position_value * requirement - collateral_value)

if __name__ == "__main__":
    intraday = repo_interest(PRINCIPAL, hours=4)
    overnight = repo_interest(PRINCIPAL, hours=24)
    print(f"borrowing {PRINCIPAL:,.0f} from 10:00 to 14:00 costs {intraday:,.2f}")
    print(f"the same loan held overnight costs {overnight:,.2f}")
    assert abs(intraday - 18.26) < 0.01, intraday
    assert abs(overnight - 6 * intraday) < 1e-9, \
        "a night is six times four hours, and costs exactly six times as much"

    # Collateral sits on ledger B; the position is margined on ledger A.
    position, collateral = 10_000_000.0, 1_000_000.0
    assert margin_call(position, collateral) == 0.0, "the book starts fully covered"

    # The crash. Collateral is worth less, and the engine is told late.
    crashed_collateral = 700_000.0
    true_call = margin_call(position, crashed_collateral)
    stale_call = margin_call(position, collateral)     # the value it still believes

    print(f"after the crash the collateral is worth {crashed_collateral:,.0f}")
    print(f"   the call that should be made: {true_call:,.0f}")
    print(f"   the call the engine makes on stale state: {stale_call:,.0f}")

    assert true_call > 0, "the position is genuinely short of collateral"
    assert stale_call == 0, "and the engine, reading the old value, asks for nothing"
    assert true_call == 300_000.0, true_call
    print("tokenised collateral moves in a message, so it can be pledged in the "
          "morning and recalled by lunch; the same link that makes the rescue fast "
          "is the link whose delay leaves the margin engine blind in a crash")
