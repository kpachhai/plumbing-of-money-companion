"""Lesson 14: the parts you have built, assembled into a clearing rail."""

MEMBERS = {"alpha": True, "bravo": True, "charlie": True, "delta": False}

# A seeded day of cross-ledger obligations: (payer, payee, amount)
DAY = [("alpha", "bravo", 400), ("bravo", "charlie", 250), ("charlie", "alpha", 300),
       ("alpha", "charlie", 150), ("bravo", "alpha", 500), ("charlie", "bravo", 200),
       ("alpha", "bravo", 100), ("charlie", "alpha", 50)]

def admitted(name: str) -> bool:
    """The KYC gate from lesson 5, now the rail's membership boundary."""
    return MEMBERS.get(name, False)

def net_positions(obligations: list) -> dict:
    """Multilateral netting, exactly as module 3 did it, now across ledgers."""
    # TODO(you): return a dict of member -> net position, positive if the member
    # is owed and negative if it owes. Every obligation credits the payee and
    # debits the payer.
    raise NotImplementedError

if __name__ == "__main__":
    assert admitted("alpha") and not admitted("delta")
    assert not admitted("echo"), "somebody who never joined is not a member"

    nets = net_positions(DAY)
    gross = sum(amount for _, _, amount in DAY)
    crossings = sum(1 for value in nets.values() if value != 0)
    settled = sum(abs(value) for value in nets.values()) / 2

    print(f"{len(DAY)} obligations, {gross:,} gross")
    for name in sorted(nets):
        print(f"   {name:>8}: {nets[name]:>+6,}")
    print(f"netted to {crossings} crossing(s) moving {settled:,.0f} in total")

    assert sum(nets.values()) == 0, "every obligation has two sides: the nets sum to zero"
    assert settled < gross / 2, "netting must cut the cash that actually crosses"
    assert crossings < len(DAY), "and cut the number of crossings too"
    saved = 1 - settled / gross
    assert saved > 0.6, f"the saving on this day is {saved:.0%}"
    print(f"the same day, {saved:.0%} less value crossing between ledgers: a rail is "
          "not one invention, it is a quoting engine, a membership rule, an atomic "
          "settlement primitive and netting, each built already")
