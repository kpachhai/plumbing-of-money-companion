"""Lesson 13: bilateral netting - settle the difference, not the traffic."""

import random

BANKS = ("Alder", "Birch", "Cedar", "Damson")
OBLIGATION_COUNT = 20


def fixture() -> list:
    """The module's obligation tape: 20 seeded USD obligations among four
    dealer banks, the dollar legs of one day of FX trades. Lessons 14 and
    15 replay this exact tape, so a faithful draw order matters: per
    obligation, payer and payee first (rng.sample), then the amount."""
    rng = random.Random(11)
    tape = []
    for _ in range(OBLIGATION_COUNT):
        payer, payee = rng.sample(BANKS, 2)
        amount = 10 * rng.randrange(1, 51)
        tape.append((payer, payee, amount))
    return tape


def positions(tape: list) -> dict:
    """Each bank's signed position over a tape: money in minus money out.

    This is the number netting must preserve. Whatever the plumbing does
    to the traffic, every bank's day has to add up to the same figure."""
    net = {name: 0 for name in BANKS}
    for payer, payee, amount in tape:
        net[payer] -= amount
        net[payee] += amount
    return net


def bilateral_net(tape: list) -> list:
    """The pairwise offset: collapse each bank pair's day to one payment.

    For each unordered pair, obligations in one direction cancel against
    obligations in the other, like compacting a log into its final state.
    What survives is a single payment of the pair's net difference - or
    nothing at all, when the pair's day cancels outright."""
    # TODO(you): the pairwise offset. For each unordered pair of banks,
    # sum the tape's obligations signed from one fixed perspective: take
    # the pair sorted alphabetically, count an amount as positive when
    # the first bank is the payer and negative when it is the payee. A
    # positive sum means first pays second; a negative sum means second
    # pays first; zero means the pair's day cancels and no payment
    # survives. Return a list of (payer, payee, amount) with amounts
    # always positive, one entry per pair with a nonzero sum, pairs in
    # sorted order - at most six payments where the tape had twenty.
    raise NotImplementedError


if __name__ == "__main__":
    tape = fixture()
    assert fixture() == tape, \
        "seeded randomness: the same day on every run, on every machine"
    netted = bilateral_net(tape)

    pair_count = len(BANKS) * (len(BANKS) - 1) // 2
    assert len(netted) <= pair_count < len(tape), \
        "one payment per pair at most: six lines can carry a whole day"
    assert len({frozenset((payer, payee)) for payer, payee, _ in netted}) \
        == len(netted), "a pair settles once: two payments between the " \
        "same two banks means the offset was not taken"
    assert all(amount > 0 for _, _, amount in netted), \
        "a net payment is a positive amount in a definite direction"
    assert positions(netted) == positions(tape), \
        "netting changes the traffic, never the positions: every bank's " \
        "day must add up to the same signed figure either way"

    gross_cash = sum(amount for _, _, amount in tape)
    net_cash = sum(amount for _, _, amount in netted)
    assert net_cash < gross_cash, \
        "offsetting flows cancel: the difference is cheaper than the traffic"

    print(f"payments before   {len(tape):5d}")
    print(f"payments after    {len(netted):5d}")
    print(f"cash moved before {gross_cash:5d}")
    print(f"cash moved after  {net_cash:5d}")
    print(f"shrinkage         {gross_cash / net_cash:5.1f}x")
    print("bilateral netting settles the difference: the traffic shrank "
          "to one payment per pair and the positions did not move")
