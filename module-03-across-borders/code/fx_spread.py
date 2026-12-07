"""Lesson 7: the FX spread - the toll collected inside the exchange rate.

The mid-market rate is the one on the news; nobody converts at it. The bank
buys your dollars at its bid and sells you dollars at its ask, and the gap
between those two prices is its fee - charged with no fee line anywhere.
This file converts 1,000 dollars at a stylised quote and prices what the
rate hid. Pure arithmetic: the ledgers sit this lesson out.
"""

MID = 150.0          # mid-market USD/JPY: 150 yen per dollar
SPREAD_BPS = 100     # the bank's full bid-ask spread: 100 bps of the mid, stylised
HALF_SPREAD = MID * SPREAD_BPS / 2 / 10_000    # 0.75 yen per dollar, each way
BID = MID - HALF_SPREAD    # 149.25: what the bank PAYS you for a dollar
ASK = MID + HALF_SPREAD    # 150.75: what the bank CHARGES you for a dollar
NOTIONAL = 1000            # the dollars being converted


def spread_cost(notional_usd: int) -> tuple[float, float, float, float]:
    """Convert dollars to yen at the bank's bid; price what the quote hid."""
    # TODO(you): four numbers, in this order:
    #   yen_received - the conversion you are actually offered: notional * BID
    #     (you are selling dollars, so the bank buys them at its LOW price);
    #   yen_at_mid   - the conversion nobody is offered: notional * MID;
    #   cost_yen     - the gap between those two;
    #   cost_bps     - that gap as basis points of the mid-rate value:
    #                  cost_yen * 10_000 / yen_at_mid.
    # Return (yen_received, yen_at_mid, cost_yen, cost_bps). Keep the
    # arithmetic in exactly this shape and every result lands exactly;
    # the assertions below compare with ==.
    raise NotImplementedError


if __name__ == "__main__":
    assert BID + ASK == 2 * MID, \
        "the quote straddles the mid symmetrically: the toll is the same in both directions"
    assert (ASK - BID) * 10_000 / MID == SPREAD_BPS, \
        "bid to ask spans the full quoted spread: 100 bps"

    yen_received, yen_at_mid, cost_yen, cost_bps = spread_cost(NOTIONAL)
    assert cost_yen == NOTIONAL * (ASK - BID) / 2, \
        "one conversion costs exactly the notional times the half-spread"
    assert cost_bps == SPREAD_BPS / 2, \
        "one way through the toll booth pays half the quoted spread: 50 bps"
    dollars_back = yen_received / ASK
    assert dollars_back < NOTIONAL, \
        "converting straight back loses money too: a round trip pays the half-spread twice"

    print(f"mid-market rate            {MID:.2f} yen per dollar")
    print(f"the bank quotes            bid {BID:.2f} / ask {ASK:.2f}  "
          f"({SPREAD_BPS} bps full spread)")
    print(f"convert {NOTIONAL:,} dollars      {yen_received:,.0f} yen at the bid")
    print(f"the mid would have given   {yen_at_mid:,.0f} yen")
    print(f"spread cost                {cost_yen:,.0f} yen = {cost_bps:.0f} bps")
    print(f"no fee appears on any statement, yet {cost_yen:,.0f} yen stayed with "
          f"the bank: the FX toll is collected inside the rate itself, and every "
          f"conversion pays half the spread")
