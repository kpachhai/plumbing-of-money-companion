"""Lesson 5: queues and the liquidity-delay trade-off, measured."""

import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

BANKS = ("Alder", "Birch", "Cedar", "Damson", "Elm", "Fir")
END_OF_DAY = 1440  # minutes; the close-of-day sweep runs here
LEVELS = (250, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500)


def customer(bank_name: str) -> str:
    return bank_name.lower() + "-co"


def fixture() -> list:
    """The module's payment set: 300 seeded payments among six banks, one day."""
    rng = random.Random(7)
    payments = []
    for _ in range(300):
        minute = rng.randrange(0, END_OF_DAY)
        payer, payee = rng.sample(BANKS, 2)
        amount = 10 * rng.randrange(1, 21)
        payments.append((minute, amount, payer, payee))
    payments.sort(key=lambda p: p[0])
    return payments


def build_world(opening_reserves: int) -> World:
    """Six banks; reserves set by endowment, deposits topped up by lending.

    Lending funds the deposits without adding reserves (loans create
    deposits - module 1, lesson 9), so opening_reserves alone decides how
    much settlement liquidity each bank posts for the day.
    """
    world = World()
    for name in BANKS:
        bank = world.admit(Bank(name))
        bank.open_deposit(customer(name))
        world.endow(name, customer(name), opening_reserves)
        bank.lend(customer(name), 100_000)
    return world


class QueuedRtgs:
    """settle_rtgs() with a central FIFO queue, wrapped around World.

    World.settle() would happily drive a bank's reserves negative; a real
    RTGS will not. The wrapper holds each payment until the payer bank's
    reserves cover it. The queue is first in, first out PER PAYING BANK:
    a bank's payments leave in the order they arrived, but one bank's stuck
    head does not hold up a different bank's ready payment. (A single
    all-banks head would jam the whole system on the first short bank;
    lesson 6 shows the jam that survives even this design.)
    """

    def __init__(self, world: World):
        self.world = world
        self.queue = []    # (arrival_minute, amount, payer_bank, payee_bank)
        self.settled = []  # (arrival_minute, settled_minute)

    def submit(self, minute: int, amount: int,
               payer_bank: str, payee_bank: str) -> None:
        self.queue.append((minute, amount, payer_bank, payee_bank))
        self.drain(minute)

    def drain(self, now: int) -> None:
        """Settle every queued payment whose paying bank can cover it.

        Each settlement delivers reserves to some payee bank, which may
        unblock a payment earlier in the queue - so rescan from the top
        after every success, and stop only on a full pass with no progress.
        """
        progressed = True
        while progressed:
            progressed = False
            blocked = set()  # banks whose oldest queued payment is stuck
            for index, item in enumerate(self.queue):
                arrival, amount, payer_bank, payee_bank = item
                if payer_bank in blocked:
                    continue  # FIFO per bank: its earlier payment goes first
                if self.world.banks[payer_bank].balance("reserves") < amount:
                    blocked.add(payer_bank)
                    continue
                self.queue.pop(index)
                self.world.submit(amount, payer_bank, customer(payer_bank),
                                  payee_bank, customer(payee_bank))
                self.world.settle()
                self.settled.append((arrival, now))
                progressed = True
                break


def mean_delay(settled: list, still_queued: list) -> float:
    """Mean minutes a payment waited, counted over EVERY payment.

    A settled payment waited from arrival to settlement. A payment still
    stuck at the close is charged its full wait to END_OF_DAY - dropping
    it from the average would make a starved system look fast, because
    only the easy payments would be left to measure.
    """
    total_wait = sum(done - arrived for arrived, done in settled)
    total_wait += sum(END_OF_DAY - arrival
                      for arrival, amount, payer, payee in still_queued)
    count = len(settled) + len(still_queued)
    assert count == 300, (
        "every fixture payment counts, settled or stuck - none may vanish "
        "from the measurement")
    return total_wait / count


def run_day(opening_reserves: int) -> QueuedRtgs:
    world = build_world(opening_reserves)
    rtgs = QueuedRtgs(world)
    for minute, amount, payer, payee in fixture():
        rtgs.submit(minute, amount, payer, payee)
    rtgs.drain(END_OF_DAY)  # the close-of-day sweep
    world.assert_world()
    assert world.total_reserves() == opening_reserves * len(BANKS), (
        "gross settlement recycles reserves between banks; it never mints "
        "them and never destroys them")
    return rtgs


if __name__ == "__main__":
    print(f"{'reserves/bank':>13s} {'posted':>7s} {'settled':>8s} "
          f"{'stuck':>6s} {'mean delay (min)':>17s}")
    frontier = []
    for level in LEVELS:
        rtgs = run_day(level)
        delay = mean_delay(rtgs.settled, rtgs.queue)
        frontier.append(delay)
        print(f"{level:13d} {level * len(BANKS):7d} {len(rtgs.settled):8d} "
              f"{len(rtgs.queue):6d} {delay:17.1f}")
    assert all(earlier >= later for earlier, later
               in zip(frontier, frontier[1:])), (
        "the frontier must slope downward: liquidity posted buys delay removed")
    assert frontier[0] > 60 and frontier[-1] < 5, (
        "the trade-off must be visible: starved reserves cost hours, ample "
        "reserves cost minutes")
    print("post less liquidity and the same payments wait longer: reserves "
          "parked and delay accepted trade off along a measurable frontier")
