"""Lesson 6: gridlock - and the offsetting pass that cures it."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank

# Three banks in a circle, each owing the next 100, each holding 10 reserves.
# Every bank is waiting to be paid before it can pay: the textbook gridlock.
CYCLE = (
    # (payer_bank, payer, payee_bank, payee, amount)
    ("Alder", "ann", "Birch", "bob", 100),
    ("Birch", "ben", "Cedar", "cara", 100),
    ("Cedar", "carl", "Alder", "ada", 100),
)
OPENING_RESERVES = 10


def build_world() -> World:
    """Each bank holds one paying customer and one receiving customer.

    The payer's deposit is funded by a 10 endowment (which sets the bank's
    reserves) plus a 90 loan (loans create deposits WITHOUT adding reserves
    - module 1, lesson 9). So every payer can afford the 100 payment, but
    every bank holds only 10 in settlement liquidity.
    """
    world = World()
    homes = {
        "Alder": ("ann", "ada"),
        "Birch": ("ben", "bob"),
        "Cedar": ("carl", "cara"),
    }
    for name, (payer, payee) in homes.items():
        bank = world.admit(Bank(name))
        bank.open_deposit(payer)
        bank.open_deposit(payee)
        world.endow(name, payer, OPENING_RESERVES)
        bank.lend(payer, 90)
    return world


def try_fifo(world: World, queue: list) -> int:
    """One FIFO drain pass: settle from the head while reserves cover it.

    This is the lesson 5 queue on the smallest possible payment set. It
    returns how many payments settled; here that number will be zero,
    every pass, forever - no ordering of these three can start, because
    the reserves each payment needs only arrive from the payment behind it.
    """
    settled = 0
    while queue:
        payer_bank, payer, payee_bank, payee, amount = queue[0]
        if world.banks[payer_bank].balance("reserves") < amount:
            break
        queue.pop(0)
        world.submit(amount, payer_bank, payer, payee_bank, payee)
        world.settle()
        settled += 1
    return settled


def offset_cycle(world: World, queue: list) -> int:
    """The liquidity-saving mechanism: settle a closed cycle all at once.

    Step 1, recognise the cycle: sum each bank's queued inflows minus
    outflows. In a closed cycle every bank's net is exactly zero - each
    is owed precisely what it owes.

    Step 2, settle the whole set as one atomic batch. The miniledger
    applies the legs one payment at a time, so reserves dip below zero
    mid-batch and return to exactly where they started; a real LSM
    computes the same end state in a single stroke, which is what
    "simultaneously" means. From outside the batch, no bank's reserves
    ever moved - the cycle needed coordination, not liquidity.
    """
    nets: dict[str, int] = {}
    for payer_bank, payer, payee_bank, payee, amount in queue:
        nets[payer_bank] = nets.get(payer_bank, 0) - amount
        nets[payee_bank] = nets.get(payee_bank, 0) + amount
    assert all(net == 0 for net in nets.values()), (
        "offsetting settles a CLOSED cycle: every bank's net must be zero, "
        f"got {nets}")
    for payer_bank, payer, payee_bank, payee, amount in queue:
        world.submit(amount, payer_bank, payer, payee_bank, payee)
    settled = world.settle()
    queue.clear()
    return settled


if __name__ == "__main__":
    world = build_world()
    queue = list(CYCLE)
    total_value = sum(amount for *_, amount in CYCLE)
    print(f"queued: {len(queue)} payments worth {total_value}, "
          f"against {3 * OPENING_RESERVES} of reserves in the whole system")

    for attempt in range(1, 11):
        assert try_fifo(world, queue) == 0, (
            "gridlock: no FIFO pass may settle anything - every bank waits "
            "to be paid before it can pay")
    assert len(queue) == 3, "the queue never drains under FIFO"
    print("FIFO drain, 10 passes: settled 0, queue still 3 - deadlock")

    reserves_before = {name: world.banks[name].balance("reserves")
                       for name in world.banks}
    assert offset_cycle(world, queue) == 3, (
        "offsetting must settle all three payments in one pass")
    assert not queue, "the queue drains the moment the cycle is offset"
    for name, before in reserves_before.items():
        assert world.banks[name].balance("reserves") == before, (
            f"{name} settled its payment without spending a single unit of "
            "reserves: each bank's inflow and outflow cancelled")
    assert world.banks["Alder"].balance("ann") == 0
    assert world.banks["Alder"].balance("ada") == 100, (
        "the payments were real: 100 moved into every receiving deposit")
    world.assert_world()
    print(f"offsetting pass: settled 3 payments worth {total_value}, "
          f"reserves unchanged at {OPENING_RESERVES} per bank")
    print("every bank waited to be paid before paying; offsetting the cycle "
          "settled all three simultaneously with no new liquidity at all")
