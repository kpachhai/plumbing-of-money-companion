"""Lesson 7: deferred net settlement - same balances, a fraction of the cash."""

import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

BANKS = ("Alder", "Birch", "Cedar", "Damson", "Elm", "Fir")
END_OF_DAY = 1440
OPENING_RESERVES = 3000  # ample: this lesson compares cash moved, not queues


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


def build_world() -> World:
    """Six banks; reserves set by endowment, deposits topped up by lending."""
    world = World()
    for name in BANKS:
        bank = world.admit(Bank(name))
        bank.open_deposit(customer(name))
        world.endow(name, customer(name), OPENING_RESERVES)
        bank.lend(customer(name), 100_000)
    return world


def settle_rtgs_all(world: World) -> int:
    """The RTGS baseline: every payment settles gross, one by one.

    Each payment moves its FULL value across the central bank the moment
    it arrives. Returns the total cash moved in reserves - by construction
    the gross value of the set.
    """
    moved = 0
    for minute, amount, payer, payee in fixture():
        world.submit(amount, payer, customer(payer), payee, customer(payee))
        world.settle()
        assert all(bank.balance("reserves") >= 0
                   for bank in world.banks.values()), (
            "the RTGS baseline must stay honestly funded: no bank may dip "
            "below zero reserves")
        moved += amount
    return moved


def net_and_settle(world: World, queued: list) -> int:
    """The cutoff: net the whole day multilaterally, settle only the nets.

    This is module 0 lesson 4's clearing-house arithmetic, now running on
    real ledgers. Per bank: inflows minus outflows = one net number. The
    customer entries post GROSS (every payee is paid in full), but each
    bank's reserve line moves only by its net, in one balanced posting -
    the offsetting flows never touch the central bank at all.

    Returns the cash actually moved in reserves: the sum of positive nets.
    """
    # TODO(you): the net-and-settle step.
    # 1. One pass over `queued`: build each bank's net (inflows minus
    #    outflows) and, per bank, its list of gross customer legs -
    #    (customer(payer), -amount) at the payer bank and
    #    (customer(payee), +amount) at the payee bank.
    # 2. Assert the nets sum to zero: one bank's receipt is another
    #    bank's payment.
    # 3. Per bank, ONE balanced posting via world.banks[name].post():
    #    all its customer legs plus ("reserves", net). Customers are paid
    #    gross; the reserve line moves only by the net.
    # 4. One central bank posting swinging every reserve line
    #    (world.central_bank.line(name)) by that bank's net.
    # 5. world.assert_world(), then return the cash actually moved: the
    #    sum of the positive nets.
    raise NotImplementedError


if __name__ == "__main__":
    world_rtgs = build_world()
    gross = settle_rtgs_all(world_rtgs)

    world_dns = build_world()
    queued = list(fixture())  # held all day: queued is not settled
    for name in BANKS:
        assert (world_dns.banks[name].balance(customer(name))
                == OPENING_RESERVES + 100_000), (
            "while payments sit in the day's queue, not one balance moves")
    net_cash = net_and_settle(world_dns, queued)

    for name in BANKS:
        assert (world_dns.banks[name].balance(customer(name))
                == world_rtgs.banks[name].balance(customer(name))), (
            "netting changes the plumbing, not the payout: every customer "
            "must end exactly where gross settlement leaves them")
        assert (world_dns.banks[name].balance("reserves")
                == world_rtgs.banks[name].balance("reserves")), (
            "reserves end where the nets say, whichever road they took")

    print(f"payments settled            {len(fixture())}")
    print(f"gross value settled         {gross}")
    print(f"cash moved over RTGS        {gross}")
    print(f"cash moved over DNS         {net_cash}")
    print(f"shrinkage                   {gross / net_cash:.1f}x")
    print("netting cancels offsetting flows and settles only the "
          "differences: that is what makes everyday payments cheap")
