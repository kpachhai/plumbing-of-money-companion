"""Lesson 3: RTGS - each payment settles at once, in full, in reserves, or waits."""

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))

from miniledger import Bank, World
from rails_workbench import BANKS, customers_of, load_fixture

LOAN_PER_CUSTOMER = 4000
GENEROUS_RESERVES = 1500


def build_world(reserves_per_bank: int) -> World:
    """Six banks; reserves posted via a treasury deposit, spending money lent.

    Endowment mints reserves and a deposit together, so parking the endowment
    in an idle treasury account leaves the reserves posted and untouched.
    Customers get their spending money as loans - deposits created WITHOUT
    reserves (module 1, lesson 9). That gap is the whole subject here: a
    payer's deposit can be good while the payer's bank is short of reserves.
    """
    world = World()
    for name in BANKS:
        bank = world.admit(Bank(name))
        treasury = f"{name.lower()}-treasury"
        bank.open_deposit(treasury)
        world.endow(name, treasury, reserves_per_bank)
        for customer in customers_of(name):
            bank.open_deposit(customer)
            bank.lend(customer, LOAN_PER_CUSTOMER)
    world.assert_world()
    return world


class RtgsRail:
    """Real-time gross settlement with one central FIFO queue.

    Each arriving payment settles immediately, individually and irrevocably -
    IF the payer bank's reserves cover its full amount. Otherwise it waits in
    the central queue. Every settlement moves reserves to some bank, so after
    each one the head of the queue is retried. Strict first-in-first-out:
    exactly the discipline whose failure mode (gridlock) lesson 6 studies.
    """

    def __init__(self, world: World):
        self.world = world
        self.fifo: list[dict] = []
        self.peak_queue = 0
        self.settled_from_queue = 0

    def reserves_cover(self, payment: dict) -> bool:
        """Can the payer's bank pay in central-bank money, right now, in full?"""
        bank = self.world.banks[payment["payer_bank"]]
        return bank.balance("reserves") >= payment["amount"]

    def _settle_now(self, payment: dict) -> None:
        """Gross settlement: this one payment, in full, immediately."""
        self.world.submit(payment["amount"], payment["payer_bank"], payment["payer"],
                          payment["payee_bank"], payment["payee"])
        self.world.settle()

    def offer(self, payment: dict) -> bool:
        """Settle on arrival if reserves cover it; otherwise join the queue.

        Returns True when the payment settled on arrival, False when it was
        delayed into the FIFO.
        """
        # TODO(you): the try-settle-else-queue step, the heart of the rail.
        # If self.reserves_cover(payment): settle it with self._settle_now(...),
        # then call self.drain() - that settlement moved reserves to the payee
        # bank, so the queue head may have become coverable - and return True.
        # Otherwise append the payment to self.fifo, raise self.peak_queue to
        # the new queue length if this is the deepest it has been, and
        # return False.
        raise NotImplementedError

    def drain(self) -> None:
        """Retry the queue head for as long as freed reserves keep covering it."""
        while self.fifo and self.reserves_cover(self.fifo[0]):
            self._settle_now(self.fifo.pop(0))
            self.settled_from_queue += 1


if __name__ == "__main__":
    payments = load_fixture()["payments"][:50]
    rail = RtgsRail(build_world(reserves_per_bank=GENEROUS_RESERVES))
    delayed = sum(0 if rail.offer(p) else 1 for p in payments)
    settled = len(rail.world.settled)
    value = sum(p.amount for p in rail.world.settled)
    rail.world.assert_world()
    assert settled == 50 and not rail.fifo, \
        "generous reserves: every payment is final by the close of day"
    assert value == sum(p["amount"] for p in payments), \
        "gross settlement: the full face value moves for every single payment"
    assert rail.settled_from_queue == delayed, \
        "every delayed payment eventually settled from the queue"
    print(f"settled {settled} of 50 payments, value {value}; "
          f"{delayed} delayed, peak queue length {rail.peak_queue}")
    print("RTGS settles one by one, in full, in central-bank reserves - "
          "the queue forms the moment reserves lag the flow")
