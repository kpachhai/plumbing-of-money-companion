"""Lesson 15: the prime broker's margin loan, and the call that follows."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

COLLATERAL_VALUE = 1000.0
LOAN = 800.0
MAX_LOAN_RATIO = 0.80   # the loan may not exceed 80% of collateral value
MARKDOWN = 0.15

def margin_call(collateral_value: float, loan: float, max_ratio: float) -> float:
    """How much must be repaid (or posted) to bring the loan back in line."""
    # TODO(you): the loan may not exceed collateral_value * max_ratio. Return
    # the shortfall (loan minus that limit) when the loan is too big, and
    # 0.0 when it is not. Never return a negative number: a broker does
    # not hand money back for being over-collateralised.
    raise NotImplementedError

if __name__ == "__main__":
    world = World()
    prime = world.admit(Bank("Prime Brokerage"))
    prime.open_deposit("fund")

    # The loan: the broker lends, and the deposit it creates IS the cash.
    prime.lend("fund", int(LOAN))
    assert prime.balance("fund") == 800 and prime.balance("loans") == 800
    world.assert_world()

    assert margin_call(COLLATERAL_VALUE, LOAN, MAX_LOAN_RATIO) == 0.0, \
        "at the opening prices the loan is exactly at its limit"

    stressed = COLLATERAL_VALUE * (1 - MARKDOWN)
    call = margin_call(stressed, LOAN, MAX_LOAN_RATIO)
    assert abs(call - 120.0) < 1e-9, call

    # Meeting the call in cash: the loan shrinks and so does the deposit.
    prime.post([("loans", -int(call)), ("fund", -int(call))], memo="margin call met")
    assert prime.balance("loans") == 680 and prime.balance("fund") == 680
    world.assert_world()
    assert margin_call(stressed, 680.0, MAX_LOAN_RATIO) == 0.0, "back inside the line"

    print(f"collateral {COLLATERAL_VALUE:.0f} supports a loan of "
          f"{COLLATERAL_VALUE * MAX_LOAN_RATIO:.0f}; the fund drew {LOAN:.0f}")
    print(f"a {MARKDOWN:.0%} markdown leaves collateral at {stressed:.0f}, "
          f"supporting only {stressed * MAX_LOAN_RATIO:.0f}: call {call:.0f}")
    print("the call is arithmetic, not judgement - and it arrives on exactly "
          "the day the collateral is hardest to sell")
