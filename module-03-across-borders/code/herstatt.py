"""Lesson 10: Herstatt risk - pay your leg first and a failure costs it all.

Two closed currency zones, one FX trade, one failure between the legs.
Alder sells 1,000 dollars to Kiri for 150,000 yen. The dollar leg settles
in New York's morning; the yen leg would settle when Tokyo's books open,
which is New York's evening. Kiri dies in the gap.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Bank, World

PRINCIPAL_USD = 1_000
PRINCIPAL_JPY = 150_000   # the same trade seen from the yen side
USD_LEG_MINUTE = 540      # 09:00 New York: Alder's dollars go out
FAILURE_MINUTE = 700      # 11:40 New York: Kiri is shut mid-trade
JPY_LEG_MINUTE = 1140     # 19:00 New York, morning in Tokyo: the yen were due


def build_zones() -> tuple[World, World]:
    """Two closed currency zones; the only bridges are nostro deposits.

    Kiri's dollars live as a deposit at Alder (Kiri's nostro); Alder's yen
    would arrive in its deposit at Kiri (Alder's nostro). Neither world can
    post into the other - that gap is the whole cross-border problem.
    """
    usd = World()
    alder = usd.admit(Bank("Alder"))
    alder.open_deposit("alder-fx-desk")   # Alder's own dollars
    alder.open_deposit("kiri-nostro")     # Kiri's dollar account at Alder
    usd.endow("Alder", "alder-fx-desk", 2 * PRINCIPAL_USD)

    jpy = World()
    kiri = jpy.admit(Bank("Kiri"))
    kiri.open_deposit("kiri-fx-desk")     # Kiri's own yen
    kiri.open_deposit("alder-nostro")     # Alder's yen account at Kiri
    jpy.endow("Kiri", "kiri-fx-desk", 2 * PRINCIPAL_JPY)
    return usd, jpy


def run_timeline(usd: World, jpy: World,
                 failure_minute: int) -> list[tuple[int, str]]:
    """The failure-injection step: replay the day with Kiri dying mid-trade.

    Returns the day's events as (minute, text) lines in minute order.
    """
    assert USD_LEG_MINUTE < failure_minute < JPY_LEG_MINUTE, \
        "this lesson studies exactly the fatal window: after paying, before being paid"
    # TODO(you): the failure-injection step.
    # The day has three scheduled moments; append one (minute, text) event
    # for each and return the list in minute order:
    #   1. USD_LEG_MINUTE - Alder pays first: submit and settle
    #      PRINCIPAL_USD from "alder-fx-desk" to "kiri-nostro", both
    #      deposits at Alder in the usd world. Event text must contain
    #      "dollar leg settles".
    #   2. failure_minute - Kiri fails. POST NOTHING: on a ledger, failure
    #      is the absence of a posting, not an entry. Event text must
    #      contain "KIRI FAILS".
    #   3. JPY_LEG_MINUTE - the yen leg was due, but its payer is dead:
    #      do not touch the jpy world at all. Event text must contain
    #      "NEVER SETTLES".
    raise NotImplementedError


if __name__ == "__main__":
    usd, jpy = build_zones()
    desk_before = usd.banks["Alder"].balance("alder-fx-desk")
    events = run_timeline(usd, jpy, FAILURE_MINUTE)

    dollars_paid = desk_before - usd.banks["Alder"].balance("alder-fx-desk")
    yen_received = jpy.banks["Kiri"].balance("alder-nostro")
    loss = dollars_paid - yen_received * PRINCIPAL_USD // PRINCIPAL_JPY

    assert dollars_paid == PRINCIPAL_USD, \
        "the dollar leg is final: settlement has no undo button (module 1, lesson 7)"
    assert usd.banks["Alder"].balance("kiri-nostro") == PRINCIPAL_USD, (
        "the dollars sit in the failed bank's nostro - part of Kiri's estate "
        "now, and Alder queues with every other creditor to get them back")
    assert yen_received == 0, \
        "the yen never came: the other half of the trade simply did not happen"
    assert loss == PRINCIPAL_USD, (
        "Herstatt risk: deliver your leg before the counterparty fails and "
        "the loss is not a spread or a fee - it is the FULL principal")
    usd.assert_world()
    jpy.assert_world()   # both worlds still balance: the loss is Alder's, not the ledger's

    print(f"FX trade: Alder sells {PRINCIPAL_USD} dollars to Kiri "
          f"for {PRINCIPAL_JPY} yen")
    for minute, text in events:
        marker = "  <-- the failure" if "KIRI FAILS" in text else ""
        print(f"minute {minute:>4}  {text}{marker}")
    print(f"loss to Alder: {loss} dollars of {PRINCIPAL_USD} principal")
    print("pay first across a border and a failure between the legs costs "
          "the full principal - not a margin, the whole payment")
