"""Lesson 14: the central counterparty - novation, netting and a waterfall."""

# (buyer, seller, amount) - one seeded day of bilateral trades
TRADES = [("A", "B", 300), ("B", "C", 250), ("C", "A", 180), ("A", "C", 120),
          ("B", "A", 90), ("C", "B", 200), ("A", "B", 60), ("B", "C", 140)]
MEMBERS = ["A", "B", "C"]

WATERFALL = [("variation margin", 150), ("defaulter's initial margin", 250),
             ("defaulter's default-fund contribution", 100),
             ("CCP capital", 80), ("surviving members' contributions", 500)]

def novate(trades: list) -> dict:
    """Replace every bilateral obligation with one net position per member."""
    # TODO(you): after novation every member faces only the CCP. Return
    # {member: net}, where a member's net is what it is owed minus what it
    # owes across all trades. The nets must sum to zero.
    raise NotImplementedError

def walk_waterfall(loss: int) -> list:
    """Absorb a default loss layer by layer, in the agreed order."""
    used, remaining = [], loss
    for name, size in WATERFALL:
        take = min(remaining, size)
        if take:
            used.append((name, take))
        remaining -= take
    assert remaining == 0, "the waterfall must be deep enough for this loss"
    return used

if __name__ == "__main__":
    gross = sum(amount for _, _, amount in TRADES)
    nets = novate(TRADES)
    assert sum(nets.values()) == 0, "net positions against the CCP must sum to zero"
    moved = sum(v for v in nets.values() if v > 0)
    for m in MEMBERS:
        print(f"member {m}: net {nets[m]:+5d} against the CCP")
    print(f"gross obligations {gross}, cash actually moved {moved}: "
          f"{gross / moved:.1f}x compression")

    used = walk_waterfall(550)
    print("a 550 default loss is absorbed:")
    for name, amount in used:
        print(f"    {name:>38}: {amount:>4d}")
    assert used[0][0] == "variation margin", "the defaulter's own money goes first"
    assert used[-1][0] == "CCP capital", "550 is absorbed before the survivors are touched"
    assert sum(a for _, a in used) == 550, "the layers absorb exactly the loss"
    print("the defaulter pays first, the CCP puts its own capital ahead of the survivors, "
          "and the order was agreed before anybody needed it")
