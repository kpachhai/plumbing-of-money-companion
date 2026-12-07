"""Lesson 6: the correspondent-chain simulator - days-not-seconds, computed.

The canonical corridor: Alder (origin, New York) forwards to Birch (its
correspondent, New York), Birch spends its Tokyo nostro at Ginkgo, Ginkgo
pays Hinoki (destination, Tokyo) - three interbank hops. Each hop takes a
flat fee; the border hop screens the payment against sanctions lists for
four hours; every hop stops forwarding at its 17:00 cutoff. The message
walks the chain on a clock; the money follows in balanced postings.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import ASSET, LIABILITY, Bank, World

DAY = 1440
CUTOFF = 1020            # 17:00: the last minute a hop still forwards today
FEE = 5                  # each hop's flat toll, whatever the amount
SCREEN_HOLD = 240        # sanctions screening on the border hop: four hours
AMOUNT = 1000
ENTRY_MINUTES = (540, 1000, 1100)    # 09:00, 16:40, 18:20
PRE_FUND = 3000          # Birch's Tokyo nostro, funded in advance (lesson 5)

# (from bank, to bank, screening hold in minutes) - three interbank hops.
HOPS = (
    ("Alder", "Birch", 0),
    ("Birch", "Ginkgo", SCREEN_HOLD),   # the border hop, where screening bites
    ("Ginkgo", "Hinoki", 0),
)


def hhmm(minute: int) -> str:
    return f"{minute // 60:02d}:{minute % 60:02d}"


def propagate(entry_minute: int) -> tuple[int, int]:
    """Walk the message down the chain; return (arrival clock, total fees).

    The clock counts minutes from 00:00 on day 0. Each hop charges its flat
    fee, sits through its screening hold if it has one, then forwards -
    unless its clock is past the 17:00 cutoff, in which case the payment
    waits for tomorrow's opening.
    """
    # TODO(you): walk the message down HOPS, keeping two counters:
    #   clock - minutes since 00:00 on day 0, starting at entry_minute;
    #   fees  - starting at 0.
    # Per hop, in this order:
    #   1. add FEE to fees (the toll is charged whether or not the hop waits);
    #   2. add the hop's hold to the clock (only the border hop has one);
    #   3. if the clock's minute-of-day, clock % DAY, is past CUTOFF, the hop
    #      has missed today: roll the clock to 00:00 tomorrow,
    #      (clock // DAY + 1) * DAY, and forward then.
    # Return (clock, fees). Order matters: screening runs before the cutoff
    # check, which is exactly how the 16:40 payment slips into tomorrow.
    raise NotImplementedError


def build_corridor() -> tuple[World, World]:
    """Two Worlds joined by one deposit: Birch's yen account at Ginkgo."""
    usd = World()
    alder = usd.admit(Bank("Alder"))
    birch = usd.admit(Bank("Birch"))
    alder.open_deposit("alice")
    usd.endow("Alder", "alice", AMOUNT * len(ENTRY_MINUTES))
    birch.open_deposit("in transit")    # value passing through Birch on its way abroad
    # Birch pre-funds its Tokyo nostro: a yen claim bought in advance against
    # dollars owed to its FX dealer - the dollar leg is lesson 7's story.
    birch.open("nostro at Ginkgo", ASSET)
    birch.open("due to fx dealer", LIABILITY)
    birch.post([("nostro at Ginkgo", PRE_FUND), ("due to fx dealer", PRE_FUND)],
               memo="pre-fund the Tokyo nostro")

    jpy = World()
    ginkgo = jpy.admit(Bank("Ginkgo"))
    hinoki = jpy.admit(Bank("Hinoki"))
    ginkgo.open_deposit("birch-nostro")
    hinoki.open_deposit("kenji")
    jpy.endow("Ginkgo", "birch-nostro", PRE_FUND)   # the funding wire, landed in Tokyo
    return usd, jpy


def send_value(usd: World, jpy: World, amount: int) -> int:
    """The money follows the message: one balanced posting set per hop.

    Returns what actually lands in kenji's account at Hinoki.
    """
    birch = usd.banks["Birch"]
    ginkgo, hinoki = jpy.banks["Ginkgo"], jpy.banks["Hinoki"]
    before = hinoki.balance("kenji")

    # hop 1: a domestic USD interbank payment, Alder to Birch
    usd.submit(amount, "Alder", "alice", "Birch", "in transit")
    usd.settle()
    birch.post([("in transit", -FEE), ("equity", FEE)], memo="hop 1 fee")
    onward = amount - FEE

    # hop 2: the border - no money crosses it; Birch spends its Tokyo nostro
    birch.post([("in transit", -onward), ("nostro at Ginkgo", -onward)],
               memo="hop 2: pay away the nostro")
    ginkgo.post([("birch-nostro", -FEE), ("equity", FEE)], memo="hop 2 fee")
    onward -= FEE

    # hop 3: a domestic JPY interbank payment, Ginkgo to Hinoki
    jpy.submit(onward, "Ginkgo", "birch-nostro", "Hinoki", "kenji")
    jpy.settle()
    hinoki.post([("kenji", -FEE), ("equity", FEE)], memo="hop 3 fee")

    assert birch.balance("nostro at Ginkgo") == ginkgo.balance("birch-nostro"), \
        "nostro and vostro must still mirror after the border hop"
    usd.assert_world()
    jpy.assert_world()
    return hinoki.balance("kenji") - before


if __name__ == "__main__":
    usd, jpy = build_corridor()
    results = []
    for entry in ENTRY_MINUTES:
        arrival, fees = propagate(entry)
        delivered = send_value(usd, jpy, AMOUNT)
        assert delivered == AMOUNT - fees, \
            "the clock and the ledgers must agree: what lands is the amount less every toll"
        results.append((entry, arrival, fees))
        print(f"sent day 0 at {hhmm(entry)} -> arrives day {arrival // DAY} at "
              f"{hhmm(arrival % DAY)}; elapsed {(arrival - entry) / 60:.1f}h, "
              f"fees {fees}, delivered {delivered}")

    (entry9, arrive9, fees9), (entry16, arrive16, fees16), \
        (entry18, arrive18, fees18) = results
    assert arrive9 // DAY == 0, \
        "the 09:00 payment clears the same afternoon: every hop makes its cutoff"
    assert arrive16 // DAY == 1, \
        "the 16:40 payment beat every cutoff on paper, but four hours of screening pushed it into tomorrow"
    assert arrive18 // DAY == 1 and arrive18 % DAY == 240, \
        "the 18:20 payment missed the first cutoff outright, then served its screening hold on day 1"
    assert fees9 == fees16 == fees18 == FEE * len(HOPS), \
        "the toll is flat: waiting costs time, never fewer fees"
    elapsed = [arrival - entry for entry, arrival, _ in results]
    assert elapsed == sorted(elapsed), \
        "the later you send, the longer the same corridor takes"
    taken = (usd.banks["Birch"].balance("equity")
             + jpy.banks["Ginkgo"].balance("equity")
             + jpy.banks["Hinoki"].balance("equity"))
    assert taken == len(ENTRY_MINUTES) * FEE * len(HOPS), \
        "every fee ends on some bank's equity: tolls reallocate, they never leak"

    print(f"same corridor, same {AMOUNT}: {elapsed[0] / 60:.1f}h, "
          f"{elapsed[1] / 60:.1f}h and {elapsed[2] / 60:.1f}h door to door - "
          f"days-not-seconds is not slow wires; it is cutoffs, screening holds "
          f"and time zones stacking")
