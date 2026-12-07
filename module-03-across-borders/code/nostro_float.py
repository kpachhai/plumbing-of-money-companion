"""Lesson 5: pre-funding and the nostro float - idle yen are never free yen.

Alder (New York) owes yen payments in Tokyo all day. Its nostro at Ginkgo
must hold the yen BEFORE the payments arrive: Tokyo will not wait while
Alder tops up. This file replays one corridor day, tracks the nostro hour
by hour, and prices the idleness - the float - at a stylised 4% a year.
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import ASSET, LIABILITY, Bank, World

HOURS = 24
DAY = HOURS * 60
FIXTURE_SIZE = 25        # the full corridor tape
REPLAY = 20              # today's obligations: the fixture's first 20 payments
FUNDING_RATE = 0.04      # what parked money costs a year, stylised
PAYEES = ("ginkgo-c1", "ginkgo-c2", "ginkgo-c3", "ginkgo-c4")


def fixture() -> list[tuple[int, str, int]]:
    """The corridor tape: seeded yen payments Alder must make in Tokyo."""
    rng = random.Random(11)
    payments = []
    for _ in range(FIXTURE_SIZE):
        minute = rng.randrange(0, DAY)
        payee = rng.choice(PAYEES)
        amount = 100 * rng.randrange(5, 100)
        payments.append((minute, payee, amount))
    payments.sort(key=lambda p: p[0])
    return payments


def build_worlds(pre_fund: int) -> tuple[World, World]:
    """New York and Tokyo: two Worlds, joined only by one deposit.

    Alder is a dollar-zone bank; Ginkgo is a yen-zone bank. Alder's account
    at Ginkgo is the bridge: Alder calls it its nostro and carries it as an
    asset, Ginkgo calls it a vostro and carries it as a liability. No other
    account touches both Worlds, so the bridge only works if it is funded
    in advance.
    """
    usd = World()
    alder = usd.admit(Bank("Alder"))
    alder.open_deposit("alma")
    usd.endow("Alder", "alma", pre_fund)    # alma's dollars fund the day (1:1, stylised)
    # Before Tokyo opens, Alder buys the day's yen: a new asset (the nostro
    # claim) against a new liability (the dollars it now owes its FX dealer).
    # Pricing that dollar leg is lesson 7's story; here we watch the yen.
    alder.open("nostro at Ginkgo", ASSET)
    alder.open("due to fx dealer", LIABILITY)
    alder.post([("nostro at Ginkgo", pre_fund), ("due to fx dealer", pre_fund)],
               memo="pre-fund the Tokyo nostro")

    jpy = World()
    ginkgo = jpy.admit(Bank("Ginkgo"))
    ginkgo.open_deposit("alder-nostro")
    for payee in PAYEES:
        ginkgo.open_deposit(payee)
    jpy.endow("Ginkgo", "alder-nostro", pre_fund)   # the funding wire lands in Tokyo
    return usd, jpy


def replay_day(usd: World, jpy: World, payments: list) -> list[int]:
    """Post the day payment by payment; snapshot the nostro at each hour's end.

    The yen leg is a real payment in the yen World. Alder's own book entry
    is a direct posting, because the World API only knows domestic payments -
    the border leg is exactly what no domestic rail can express.
    """
    alder, ginkgo = usd.banks["Alder"], jpy.banks["Ginkgo"]
    queue = list(payments)
    snapshots = []
    for hour in range(HOURS):
        while queue and queue[0][0] < (hour + 1) * 60:
            minute, payee, amount = queue.pop(0)
            jpy.submit(amount, "Ginkgo", "alder-nostro", "Ginkgo", payee)
            jpy.settle()
            alder.post([("nostro at Ginkgo", -amount), ("alma", -amount)],
                       memo=f"paid {payee} from the nostro")
            assert alder.balance("nostro at Ginkgo") == ginkgo.balance("alder-nostro"), \
                "one account, two names: nostro and vostro must mirror after every payment"
        snapshots.append(ginkgo.balance("alder-nostro"))
    usd.assert_world()
    jpy.assert_world()
    return snapshots


def hourly_float(pre_fund: int, payments: list) -> tuple[list[int], float]:
    """The float: the nostro balance at each hour's end, and its daily average."""
    # TODO(you): walk the day hour by hour, exactly as replay_day does on the
    # real ledgers, but in plain arithmetic:
    #   - start from pre_fund, the balance wired in before Tokyo opened;
    #   - for each hour h in 0..23, subtract every payment whose minute falls
    #     before the hour's end, minute < (h + 1) * 60 (the tape is already
    #     sorted by minute), and record the balance at the hour's end;
    #   - the float is the average of the 24 recorded balances.
    # Return (balances, float_average). The __main__ block checks your list
    # against the ledger replay hour for hour, so an off-by-one hour boundary
    # fails loudly.
    raise NotImplementedError


if __name__ == "__main__":
    payments = fixture()[:REPLAY]
    pre_fund = sum(amount for _, _, amount in payments)

    usd, jpy = build_worlds(pre_fund)
    ledger_hours = replay_day(usd, jpy, payments)

    balances, average_float = hourly_float(pre_fund, payments)
    assert balances == ledger_hours, \
        "the arithmetic must reproduce what the ledgers actually did, hour for hour"
    assert balances == sorted(balances, reverse=True), \
        "pre-funding only drains: nothing tops the nostro up mid-day"
    assert balances[-1] == 0, \
        "the pre-fund was sized to the day: by midnight every yen has been paid away"
    assert sum(balances) == sum(amount * (minute // 60)
                                for minute, _, amount in payments), \
        "each yen idles until the hour its payment leaves: the late payments build the float"
    assert 0 < average_float < pre_fund, \
        "the float is real money, and less than the head start itself"

    annual_cost = average_float * FUNDING_RATE
    print(f"corridor day: {REPLAY} payments, {pre_fund:,} yen pre-funded "
          f"before Tokyo opened")
    print("nostro at 06:00 / 12:00 / 18:00 / 24:00:   "
          + " / ".join(f"{balances[h]:,}" for h in (5, 11, 17, 23)) + " yen")
    print(f"average idle balance (the float)   {average_float:,.0f} yen")
    print(f"stylised annual cost at 4%         {annual_cost:,.0f} yen")
    print(f"the yen had to be in Tokyo before the payments were, so on an average "
          f"hour {average_float:,.0f} yen sat doing nothing; at 4% that head start "
          f"costs {annual_cost:,.0f} yen a year - multiply by every corridor on "
          f"Earth and pre-funding is trillions parked idle")
