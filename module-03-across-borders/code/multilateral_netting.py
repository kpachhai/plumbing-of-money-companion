"""Lesson 14: multilateral netting - one hub, one position per bank."""

import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

BANKS = ("Alder", "Birch", "Cedar", "Damson")
OBLIGATION_COUNT = 20
OPENING = 20_000    # ample: this lesson compares roads, not queues


def desk(bank_name: str) -> str:
    """Each dealer bank's FX desk, modelled as its one deposit customer."""
    return bank_name.lower() + "-desk"


def fixture() -> list:
    """Lesson 13's obligation tape, replayed byte for byte: 20 seeded USD
    obligations among four dealer banks, one day of FX-trade dollar legs."""
    rng = random.Random(11)
    tape = []
    for _ in range(OBLIGATION_COUNT):
        payer, payee = rng.sample(BANKS, 2)
        amount = 10 * rng.randrange(1, 51)
        tape.append((payer, payee, amount))
    return tape


def build_world() -> World:
    """One currency zone: four banks and their desks on real ledgers.

    The tape is the dollar legs of the day's FX trades, so it settles
    domestically - the yen legs are another World's business, netted the
    same way in Tokyo."""
    world = World()
    for name in BANKS:
        bank = world.admit(Bank(name))
        bank.open_deposit(desk(name))
        world.endow(name, desk(name), OPENING)
    return world


def settle_gross(world: World) -> int:
    """The baseline: every obligation settles in full, one by one, moving
    its whole value in reserves across the central bank. Returns the cash
    moved - by construction the gross value of the tape."""
    moved = 0
    for payer, payee, amount in fixture():
        world.submit(amount, payer, desk(payer), payee, desk(payee))
        world.settle()
        moved += amount
    return moved


def multilateral_positions(tape: list) -> dict:
    """The hub's arithmetic: net each bank against EVERYBODY at once.

    Module 0 lesson 4 did this on paper; here it runs against the live
    tape. One pass, one signed number per bank: everything it is owed
    minus everything it owes, counterparty by counterparty forgotten."""
    # TODO(you): the multilateral position computation. Start every bank
    # at zero. Walk the tape once: each obligation lowers its payer's
    # position by the amount and raises its payee's by the same amount -
    # WHO the counterparty was is deliberately forgotten, because against
    # the hub only the totals matter. Return {bank_name: signed_position}
    # for all four banks; the positions must sum to zero, and
    # settle_nets() will move each bank's reserves by exactly its number.
    raise NotImplementedError


def settle_nets(world: World, tape: list) -> int:
    """Settle the whole day as one net payment per bank via the central bank.

    Desk entries post gross - every payee is paid in full - but each
    bank's reserve line moves only by its single hub position, in one
    balanced posting. Returns the cash actually moved in reserves: the
    sum of the positive nets."""
    nets = multilateral_positions(tape)
    assert sum(nets.values()) == 0, \
        "nets must sum to zero: one bank's receipt is another's payment"
    legs = {name: [] for name in BANKS}
    for payer, payee, amount in tape:
        legs[payer].append((desk(payer), -amount))
        legs[payee].append((desk(payee), amount))
    for name in BANKS:
        assert world.banks[name].balance("reserves") + nets[name] >= 0, \
            f"{name} must cover only its NET position - that is the saving"
        world.banks[name].post(
            legs[name] + [("reserves", nets[name])],
            memo="hub cutoff: desks gross, reserves net")
    world.central_bank.post(
        [(world.central_bank.line(name), nets[name]) for name in BANKS],
        memo="hub cutoff reserve legs")
    world.assert_world()
    return sum(net for net in nets.values() if net > 0)


if __name__ == "__main__":
    tape = fixture()
    gross_world = build_world()
    gross_cash = settle_gross(gross_world)

    hub_world = build_world()
    nets = multilateral_positions(tape)
    assert sum(nets.values()) == 0, \
        "the hub creates no money: the four positions cancel exactly"
    hub_cash = settle_nets(hub_world, tape)

    for name in BANKS:
        assert (hub_world.banks[name].balance(desk(name))
                == gross_world.banks[name].balance(desk(name))), \
            "the hub changes the plumbing, not the payout: every desk " \
            "must end exactly where gross settlement leaves it"
        assert (hub_world.banks[name].balance("reserves")
                == gross_world.banks[name].balance("reserves")), \
            "reserves end where the nets say, whichever road they took"

    hub_payments = sum(1 for net in nets.values() if net != 0)
    print(f"{'bank':8s} {'position':>9s}")
    for name in BANKS:
        print(f"{name:8s} {nets[name]:+9d}")
    print(f"payments, gross          {len(tape):5d}")
    print(f"payments, via the hub    {hub_payments:5d}")
    print(f"cash moved, gross        {gross_cash:5d}")
    print(f"cash moved, via the hub  {hub_cash:5d}")
    print(f"shrinkage                {gross_cash / hub_cash:5.1f}x")
    print("the hub nets each bank against everybody: one payment per "
          "bank, a fraction of the cash, and the same balances as gross")
