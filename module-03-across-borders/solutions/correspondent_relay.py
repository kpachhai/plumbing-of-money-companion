"""Lesson 3: the correspondent relay - one payment, three hops, one long hold.

Kiri (yen zone) opens a deposit account FOR Alder (a dollar-zone bank) on
Kiri's own books. Seen from Alder, that is "our account at Kiri" - the
nostro. This file hand-walks one payment across the border: the dollar leg
settles at home, the instruction hops the border and hits a sanctions
screen, and the yen leg pays out of Alder's parked balance. Amounts are
dollar-equivalent units; the currency toll is priced later in the module.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Bank, LedgerError, World

AMOUNT = 2_400          # dollar-equivalent
SEND_MINUTE = 540       # ann asks at 9am, dollar-zone time
MESSAGE_MINUTES = 4     # the instruction's border crossing (lesson 2's relay)
SCREENING_HOLD = 240    # the named delay: four hours in the compliance queue
PREFUND = 50_000        # the balance Alder keeps at Kiri
WATCHLIST = ("hollis mercer", "vex holdings")   # names Kiri must not pay


def build_zones() -> tuple[World, World]:
    """Two closed zones and the one account that will carry the payment."""
    usd = World()
    alder = usd.admit(Bank("Alder"))
    alder.open_deposit("ann")
    # Alder's own settlement account: where a customer's dollars stop when
    # the payment leaves the dollar zone. The dollars never cross the
    # border; they change owner at home.
    alder.open_deposit("alder settlement")
    usd.endow("Alder", "ann", 10_000)

    jpy = World()
    kiri = jpy.admit(Bank("Kiri"))
    kiri.open_deposit("hana")
    jpy.endow("Kiri", "hana", 2_000)
    # Kiri opens a deposit account FOR Alder on Kiri's own books. From
    # where Alder sits this is "our account at Kiri" - the nostro.
    # Lesson 4 looks at this same account from both sides.
    kiri.open_deposit("alder")
    jpy.endow("Kiri", "alder", PREFUND)
    return usd, jpy


def screen(payee: str, minute: int) -> int:
    """The compliance hop: check the payee against the watchlist, hold, release.

    Screening happens to every payment, match or not; the hold is the wait
    while human eyes clear the near-misses. A true match is not delayed -
    it is refused. Returns the release minute.
    """
    for listed in WATCHLIST:
        if payee == listed:
            raise LedgerError(f"REFUSED: {payee!r} is on the watchlist")
    release = minute + SCREENING_HOLD
    print(f"minute {minute:>4}  hop 2: screening at Kiri - {payee!r} checked "
          f"against {len(WATCHLIST)} listed names, no match; held until "
          f"minute {release} anyway (the queue for human eyes)")
    return release


def yen_leg(jpy: World, amount: int) -> None:
    """The destination leg: Kiri pays hana out of Alder's balance at Kiri.

    One balanced posting on Kiri's books, two legs, both liabilities:
    Alder's account down by amount, hana's account up by the same. No
    reserves move and no central bank is involved - the border was crossed
    by a message and an already-parked balance, not by money in flight.
    """
    jpy.banks["Kiri"].post(
        [("alder", -amount), ("hana", amount)],
        memo="correspondent payout: debit Alder's account, credit hana",
    )
    jpy.assert_world()


if __name__ == "__main__":
    usd, jpy = build_zones()
    alder, kiri = usd.banks["Alder"], jpy.banks["Kiri"]

    # Hop 1 - the dollar leg, settled entirely inside the dollar zone.
    usd.submit(AMOUNT, "Alder", "ann", "Alder", "alder settlement")
    assert usd.settle() == 1, "the dollar leg is an ordinary on-us payment"
    print(f"minute {SEND_MINUTE:>4}  hop 1: dollar leg at Alder - "
          f"ann {-AMOUNT:+}, alder settlement {AMOUNT:+}; the dollars stop "
          f"here, on Alder's own books")
    assert alder.balance("ann") == 10_000 - AMOUNT, \
        "ann has paid: her deposit is down by the full amount"
    assert alder.balance("alder settlement") == AMOUNT, \
        "the dollars now belong to Alder - they will never leave this World"

    # Hop 2 - the instruction crosses (lesson 2's relay) and hits screening.
    arrival = SEND_MINUTE + MESSAGE_MINUTES
    release = screen("hana", arrival)

    hana_before = kiri.balance("hana")
    nostro_before = kiri.balance("alder")

    # Hop 3 - the yen leg, released after the hold.
    yen_leg(jpy, AMOUNT)
    print(f"minute {release:>4}  hop 3: yen leg at Kiri - alder {-AMOUNT:+}, "
          f"hana {AMOUNT:+}; paid from the balance Alder already parked there")

    assert kiri.balance("hana") == hana_before + AMOUNT, \
        "hana is paid in full, in her own zone, by her own bank"
    assert kiri.balance("alder") == nostro_before - AMOUNT, \
        "the cost came out of Alder's account at Kiri - the nostro drained"
    usd.assert_world()
    jpy.assert_world()

    total_minutes = release - SEND_MINUTE
    assert total_minutes == MESSAGE_MINUTES + SCREENING_HOLD, \
        "the travel time is the message plus the hold; the ledger edits are instant"
    print(f"relay complete: three hops, every ledger balanced, and the "
          f"screening hold was {SCREENING_HOLD} of the {total_minutes} "
          f"minutes - compliance, not distance, set the travel time")
