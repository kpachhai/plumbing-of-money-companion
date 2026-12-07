"""Lesson 8: inside the batch day - cutoffs, a bounce, and the return path."""

import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

BANKS = ("Alder", "Birch", "Cedar", "Damson", "Elm", "Fir")
END_OF_DAY = 1440
CUTOFFS = (720, 1200)    # two settlement cycles; after 1200, tomorrow
OPENING_RESERVES = 3000
DOOMED = (300, 140, "Alder", "alder-co", "Fir", "fir-shop")


def customer(bank_name: str) -> str:
    return bank_name.lower() + "-co"


def fixture() -> list:
    """The module's 300-payment set, plus one payment doomed to bounce.

    Payments here carry named accounts on both sides:
    (minute, amount, payer_bank, payer_account, payee_bank, payee_account).
    The doomed payment is written at minute 300 to fir-shop, an account
    that will be frozen before any cutoff runs. On a deferred rail nothing
    checks the payee when the instruction is written - only when the file
    is processed. That gap is this lesson.
    """
    rng = random.Random(7)
    payments = []
    for _ in range(300):
        minute = rng.randrange(0, END_OF_DAY)
        payer, payee = rng.sample(BANKS, 2)
        amount = 10 * rng.randrange(1, 21)
        payments.append((minute, amount, payer, customer(payer),
                         payee, customer(payee)))
    payments.append(DOOMED)
    payments.sort(key=lambda p: p[0])
    return payments


def build_world() -> World:
    """Six banks, each with a customer, an unapplied account, ample deposits.

    "unapplied" is the receiving bank's holding pen: money that arrived in
    a batch but could not be credited to anyone. It is a liability like any
    deposit - the bank owes it, just not yet to a named customer.
    """
    world = World()
    for name in BANKS:
        bank = world.admit(Bank(name))
        bank.open_deposit(customer(name))
        bank.open_deposit("unapplied")
        world.endow(name, customer(name), OPENING_RESERVES)
        bank.lend(customer(name), 100_000)
    world.banks["Fir"].open_deposit("fir-shop")
    return world


def net_and_settle(world: World, batch: list) -> tuple:
    """One settlement cycle: net the batch, settle nets, flag the bounces.

    Same arithmetic as lesson 7, with one addition: a credit whose payee
    account no longer exists cannot be applied, but the money has already
    moved at net - so the receiving bank books it to "unapplied" and the
    payment joins the return list for the NEXT cycle. Arrived, not final.
    Returns (cash_moved, bounced_payments).
    """
    nets = {name: 0 for name in BANKS}
    legs = {name: [] for name in BANKS}
    bounced = []
    for payment in batch:
        minute, amount, payer_bank, payer_acct, payee_bank, payee_acct = payment
        nets[payer_bank] -= amount
        nets[payee_bank] += amount
        legs[payer_bank].append((payer_acct, -amount))
        if payee_acct in world.banks[payee_bank].accounts:
            legs[payee_bank].append((payee_acct, amount))
        else:
            legs[payee_bank].append(("unapplied", amount))
            bounced.append(payment)
    assert sum(nets.values()) == 0, (
        "multilateral nets must sum to zero: one bank's receipt is another "
        "bank's payment")
    for name in BANKS:
        assert world.banks[name].balance("reserves") + nets[name] >= 0, (
            f"{name} must cover only its NET debit at the cutoff - that "
            "cover is the whole saving")
        world.banks[name].post(
            legs[name] + [("reserves", nets[name])],
            memo="batch cutoff: customers gross, reserves net")
    world.central_bank.post(
        [(world.central_bank.line(name), nets[name]) for name in BANKS],
        memo="batch cutoff reserve legs")
    world.assert_world()
    return sum(net for net in nets.values() if net > 0), bounced


def return_unpaid(world: World, payment: tuple) -> None:
    """The return path: send the money back, as a payment in reverse.

    Nothing is deleted or edited - a ledger only ever adds entries. The
    receiving bank empties its unapplied holding pen back across the
    central bank, and the originating bank re-credits its customer. The
    same three ledgers that settled the payment now settle its mirror
    image, and every balanced-posting rule holds on the way back too.
    """
    minute, amount, payer_bank, payer_acct, payee_bank, payee_acct = payment
    # TODO(you): the return-path posting - a payment in reverse, three
    # balanced postings on the same three ledgers that settled it:
    # 1. the receiving bank empties its holding pen:
    #    ("unapplied", -amount) against ("reserves", -amount);
    # 2. the originating bank re-credits its customer:
    #    ("reserves", +amount) against (payer_acct, +amount);
    # 3. the central bank swings the reserve lines back: payee bank's
    #    line down by amount, payer bank's line up by amount;
    # then world.assert_world(). Nothing is deleted or edited - the
    # ledger only ever adds entries.
    raise NotImplementedError


if __name__ == "__main__":
    world = build_world()
    # The shop's account is frozen before any file is processed. The
    # instruction to pay it was already written - and nothing stops it.
    del world.banks["Fir"].accounts["fir-shop"]

    payments = fixture()
    batches = [
        [p for p in payments if p[0] <= CUTOFFS[0]],
        [p for p in payments if CUTOFFS[0] < p[0] <= CUTOFFS[1]],
    ]
    rolled = [p for p in payments if p[0] > CUTOFFS[1]]

    cash_1, bounced = net_and_settle(world, batches[0])
    assert bounced == [DOOMED], (
        "exactly one payment bounces: the credit to the frozen account")
    assert world.banks["Fir"].balance("unapplied") == DOOMED[1], (
        "the bounced money arrived at Fir and sits in the holding pen - "
        "arrived is not the same as final")
    print(f"cycle 1 (cutoff {CUTOFFS[0]:>4d}): settled {len(batches[0]):3d} "
          f"payments, cash moved {cash_1}, bounced {len(bounced)}")

    payer_before = world.banks["Alder"].balance("alder-co")
    for payment in bounced:
        return_unpaid(world, payment)
    assert world.banks["Fir"].balance("unapplied") == 0, (
        "the holding pen must empty: unapplied money is owed back, not kept")
    assert world.banks["Alder"].balance("alder-co") == payer_before + DOOMED[1], (
        "the originator is made whole by a NEW compensating entry, not by "
        "erasing the old one")
    cash_2, bounced_2 = net_and_settle(world, batches[1])
    assert not bounced_2, "cycle 2 has no frozen payees, nothing bounces"
    print(f"cycle 2 (cutoff {CUTOFFS[1]:>4d}): settled {len(batches[1]):3d} "
          f"payments, cash moved {cash_2}, returned 1 unpaid from cycle 1")

    assert world.total_reserves() == OPENING_RESERVES * len(BANKS), (
        "cutoffs, bounces and returns move reserves around; they never "
        "create or destroy them")
    world.assert_world()

    settled = len(batches[0]) + len(batches[1]) - len(bounced)
    print(f"the day's ledger: settled {settled}, "
          f"rolled to tomorrow {len(rolled)}, returned {len(bounced)}")
    print("a batch entry can bounce after the batch settles: on deferred "
          "rails, arrived is not the same as final")
