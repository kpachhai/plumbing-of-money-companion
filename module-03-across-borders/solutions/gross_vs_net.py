"""Lesson 15: gross versus net - cash moved falls, exposure concentrates."""

import random

BANKS = ("Alder", "Birch", "Cedar", "Damson")
OBLIGATION_COUNT = 20
HUB = "the hub"


def fixture() -> list:
    """The same obligation tape lessons 13 and 14 settled: 20 seeded USD
    obligations among four dealer banks, one day of FX-trade dollar legs."""
    rng = random.Random(11)
    tape = []
    for _ in range(OBLIGATION_COUNT):
        payer, payee = rng.sample(BANKS, 2)
        amount = 10 * rng.randrange(1, 51)
        tape.append((payer, payee, amount))
    return tape


def bilateral_net(tape: list) -> list:
    """Lesson 13's pairwise offset, compact: one payment per bank pair."""
    owed = {}
    for payer, payee, amount in tape:
        first, second = sorted((payer, payee))
        sign = 1 if payer == first else -1
        owed[(first, second)] = owed.get((first, second), 0) + sign * amount
    payments = []
    for (first, second), net in sorted(owed.items()):
        if net > 0:
            payments.append((first, second, net))
        elif net < 0:
            payments.append((second, first, -net))
    return payments


def multilateral_positions(tape: list) -> dict:
    """Lesson 14's hub arithmetic, compact: one signed position per bank."""
    net = {name: 0 for name in BANKS}
    for payer, payee, amount in tape:
        net[payer] -= amount
        net[payee] += amount
    return net


# -- the day as a stream of events ------------------------------------------
# Each settlement mode is the same trades wearing different plumbing, told
# as ("owe", debtor, creditor, amount) and ("pay", debtor, creditor, amount)
# events in time order. What differs is WHO ends up owing WHOM, and for
# HOW LONG - which is exactly where the risk lives.

def events_gross(tape: list) -> list:
    """Gross: every obligation settles the moment it arises, in full.
    Nothing accrues; money is owed for one instant at a time."""
    events = []
    for payer, payee, amount in tape:
        events.append(("owe", payer, payee, amount))
        events.append(("pay", payer, payee, amount))
    return events


def events_bilateral(tape: list) -> list:
    """Bilateral: obligations stand open all day, offsetting within each
    pair; at the cutoff every pair settles its single net difference."""
    events = [("owe", payer, payee, amount) for payer, payee, amount in tape]
    events += [("pay", payer, payee, amount)
               for payer, payee, amount in bilateral_net(tape)]
    return events


def events_multilateral(tape: list) -> list:
    """Multilateral: every obligation is novated to the hub the moment it
    arises - the payer owes the hub and the hub owes the payee - then at
    the cutoff each bank settles one net position against the hub."""
    events = []
    for payer, payee, amount in tape:
        events.append(("owe", payer, HUB, amount))
        events.append(("owe", HUB, payee, amount))
    nets = multilateral_positions(tape)
    for name, net in sorted(nets.items()):
        if net < 0:
            events.append(("pay", name, HUB, -net))
    for name, net in sorted(nets.items()):
        if net > 0:
            events.append(("pay", HUB, name, net))
    return events


def peak_exposure(events: list) -> int:
    """The exposure tracker: the largest net amount owed to any one
    participant at any point in the day.

    A running book nets each ordered debtor-creditor channel. After every
    event, a participant's exposure is the sum, over its counterparties,
    of what each still owes it net of the reverse direction; the tracker
    returns the largest exposure anyone carried at any moment. The hub is
    a participant too - that is the whole point."""
    book = {}
    parties = set()
    peak = 0
    for kind, debtor, creditor, amount in events:
        delta = amount if kind == "owe" else -amount
        book[(debtor, creditor)] = book.get((debtor, creditor), 0) + delta
        parties.add(debtor)
        parties.add(creditor)
        for name in parties:
            owed_to = sum(
                max(0, book.get((other, name), 0) - book.get((name, other), 0))
                for other in parties if other != name)
            peak = max(peak, owed_to)
    return peak


if __name__ == "__main__":
    tape = fixture()
    nets = multilateral_positions(tape)
    modes = [
        ("gross", len(tape),
         sum(amount for _, _, amount in tape),
         peak_exposure(events_gross(tape))),
        ("bilateral net", len(bilateral_net(tape)),
         sum(amount for _, _, amount in bilateral_net(tape)),
         peak_exposure(events_bilateral(tape))),
        ("multilateral net", sum(1 for net in nets.values() if net != 0),
         sum(net for net in nets.values() if net > 0),
         peak_exposure(events_multilateral(tape))),
    ]

    print(f"{'mode':17s} {'payments':>8s} {'cash moved':>11s} {'peak exposure':>14s}")
    for name, payments, cash, exposure in modes:
        print(f"{name:17s} {payments:8d} {cash:11d} {exposure:14d}")

    (_, gross_n, gross_cash, gross_peak) = modes[0]
    (_, bi_n, bi_cash, bi_peak) = modes[1]
    (_, multi_n, multi_cash, multi_peak) = modes[2]
    assert gross_n > bi_n > multi_n, \
        "each netting step carries the same day in fewer payments"
    assert gross_cash > bi_cash > multi_cash, \
        "each netting step cancels more offsetting flow: cash moved falls"
    assert gross_peak == max(amount for _, _, amount in tape), \
        "under gross settlement nothing accrues: the biggest exposure is " \
        "one payment, for one instant"
    assert gross_peak < bi_peak < multi_peak, \
        "each netting step lets obligations stand longer and pile higher: " \
        "peak exposure rises as cash moved falls"
    assert multi_peak > multi_cash, \
        "mid-day the hub is owed more than the cutoff nets suggest: " \
        "exposure peaks before offsets finish arriving"

    print("cash falls, concentration rises: netting buys cheap settlement "
          "by letting exposures stand and pointing them at one hub")
