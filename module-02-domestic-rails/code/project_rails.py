"""Lesson 16 milestone: one payment set, three rails, one truth.

The module's engines, compact: immediate-settle RTGS, deferred
multilateral-net batch with two cutoffs, and prefunded instant. If your
own lesson 3, 7 and 9 wrappers live importable on sys.path, swap these
for them; the measurements must not change.
"""
import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank

BANKS = ("Alder", "Birch", "Cedar", "Damson", "Elm", "Fir")
N_PAYMENTS = 300
OPENING, CUTOFF_ONE, CUTOFF_TWO = 480, 720, 1020   # 08:00, 12:00, 17:00
DAY = 1440                                         # minutes in a day
ENDOWMENT = 100_000


def customer(bank_name: str) -> str:
    return bank_name.lower() + "-co"


def make_fixture():
    """The module's seeded payment set: 300 payments among six banks
    across one simulated 24-hour day, sorted by arrival minute."""
    rng = random.Random(7)
    payments = []
    for _ in range(N_PAYMENTS):
        payer = rng.randrange(len(BANKS))
        payee = (payer + rng.randrange(1, len(BANKS))) % len(BANKS)
        minute = rng.randrange(0, DAY)
        amount = rng.randrange(1, 50) * 10
        payments.append((minute, amount, BANKS[payer], BANKS[payee]))
    payments.sort()
    return payments


def build_world() -> World:
    world = World()
    for name in BANKS:
        world.admit(Bank(name)).open_deposit(customer(name))
        world.endow(name, customer(name), ENDOWMENT)
    return world


# -- when each rail reaches finality ---------------------------------------
def rtgs_settle_time(minute: int) -> int:
    """RTGS is immediate - while the system is open (08:00 to 17:00)."""
    if minute < OPENING:
        return OPENING
    if minute <= CUTOFF_TWO:
        return minute
    return DAY + OPENING            # after close: next day's opening


def dns_settle_time(minute: int) -> int:
    """Deferred net settles only at the cutoffs; miss the last one and
    the payment waits for tomorrow's first cycle."""
    if minute <= CUTOFF_ONE:
        return CUTOFF_ONE
    if minute <= CUTOFF_TWO:
        return CUTOFF_TWO
    return DAY + CUTOFF_ONE


def instant_settle_time(minute: int) -> int:
    """Instant is always on: finality the minute the payment arrives."""
    return minute


# -- the three engines ------------------------------------------------------
def run_rtgs(fixture):
    """Gross settlement: every payment moves its full value in reserves."""
    world = build_world()
    cash_moved = 0
    delays, finals = [], []
    for minute, amount, payer_bank, payee_bank in fixture:
        world.submit(amount, payer_bank, customer(payer_bank),
                     payee_bank, customer(payee_bank))
        world.settle()
        cash_moved += amount
        settled_at = rtgs_settle_time(minute)
        delays.append(settled_at - minute)
        finals.append(settled_at)
    return world, cash_moved, delays, finals


def run_dns(fixture):
    """Deferred net: hold payments to a cutoff, settle only the differences."""
    world = build_world()
    cash_moved = 0
    delays, finals = [], []
    batches: dict[int, list] = {}
    for minute, amount, payer_bank, payee_bank in fixture:
        settled_at = dns_settle_time(minute)
        batches.setdefault(settled_at, []).append((amount, payer_bank, payee_bank))
        delays.append(settled_at - minute)
        finals.append(settled_at)
    for settled_at in sorted(batches):
        cash_moved += settle_net_cycle(world, batches[settled_at])
    return world, cash_moved, delays, finals


def settle_net_cycle(world: World, batch) -> int:
    """One netting cycle: customer legs post in full; reserves move only
    by each bank's NET position, and the nets sum to zero by construction."""
    net = {name: 0 for name in BANKS}
    customer_legs = {name: [] for name in BANKS}
    for amount, payer_bank, payee_bank in batch:
        net[payer_bank] -= amount
        net[payee_bank] += amount
        customer_legs[payer_bank].append((customer(payer_bank), -amount))
        customer_legs[payee_bank].append((customer(payee_bank), amount))
    for name in BANKS:
        if customer_legs[name]:
            world.banks[name].post(
                customer_legs[name] + [("reserves", net[name])],
                memo="net settlement cycle")
    line = world.central_bank.line
    reserve_legs = [(line(name), net[name]) for name in BANKS if net[name]]
    if reserve_legs:
        world.central_bank.post(reserve_legs, memo="net settlement cycle")
    world.assert_world()
    return sum(position for position in net.values() if position > 0)


def run_instant(fixture):
    """Prefunded instant: the ENDOWMENT is the pre-positioned liquidity;
    always-on is paid for with money parked before any payment arrives."""
    world = build_world()
    cash_moved = 0
    delays, finals = [], []
    for minute, amount, payer_bank, payee_bank in fixture:
        world.submit(amount, payer_bank, customer(payer_bank),
                     payee_bank, customer(payee_bank))
        world.settle()
        cash_moved += amount
        settled_at = instant_settle_time(minute)
        delays.append(settled_at - minute)
        finals.append(settled_at)
    return world, cash_moved, delays, finals


ENGINES = [
    ("RTGS", run_rtgs, rtgs_settle_time),
    ("deferred net", run_dns, dns_settle_time),
    ("instant", run_instant, instant_settle_time),
]


def customer_balances(world: World) -> dict:
    return {name: world.banks[name].balance(customer(name)) for name in BANKS}


def run_comparison(fixture):
    """The three-rail loop: same fixture, three engines, one table."""
    # TODO(you): for each (name, engine, settle_time) in ENGINES:
    # 1. run the engine on the fixture: world, cash_moved, delays, finals;
    # 2. mean delay = sum(delays) / len(delays);
    # 3. settled by cutoff = how many finals land before DAY ends -
    #    after-hours arrivals on RTGS and batch rails wait for tomorrow;
    # 4. works at midnight = does a payment arriving at minute DAY - 1
    #    reach finality within five minutes under settle_time? "yes"/"no";
    # 5. snapshot customer_balances(world) - the truth the rails must share.
    # Return (rows, snapshots): rows of (name, cash_moved, mean_delay,
    # by_cutoff, midnight); snapshots, the three balance dicts.
    raise NotImplementedError


def demo() -> None:
    fixture = make_fixture()
    gross = sum(amount for _, amount, _, _ in fixture)
    print(f"fixture: {N_PAYMENTS} payments among {len(BANKS)} banks, "
          f"gross value {gross}")
    rows, snapshots = run_comparison(fixture)

    print(f"{'rail':14s} {'cash moved':>10s} {'mean delay':>14s} "
          f"{'by cutoff':>11s} {'midnight':>9s}")
    for name, cash_moved, mean_delay, by_cutoff, midnight in rows:
        print(f"{name:14s} {cash_moved:10d} {mean_delay:10.1f} min "
              f"{by_cutoff:7d}/{N_PAYMENTS} {midnight:>9s}")

    rtgs_cash, dns_cash, instant_cash = (row[1] for row in rows)
    assert rtgs_cash == gross, (
        "RTGS is gross: every payment moves its full value in reserves")
    assert dns_cash < rtgs_cash, (
        "netting is why batch rails are cheap: offsetting flows cancel "
        "before any reserve moves")
    assert instant_cash == gross and rows[2][2] == 0, (
        "instant moves gross value with zero delay; its price is the "
        "liquidity parked in advance")
    assert rows[2][3] == N_PAYMENTS > rows[0][3], (
        "always on means no stranded evenings: only the instant rail "
        "settles every payment the day it arrives")
    assert snapshots[0] == snapshots[1] == snapshots[2], (
        "the rails differ in WHEN and in HOW MUCH CASH, never in WHERE "
        "the money ends: final customer balances must agree")
    print("three rails, one ledger, one truth: the balances agree")


if __name__ == "__main__":
    demo()
