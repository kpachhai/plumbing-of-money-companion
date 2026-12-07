"""Lesson 11: the versus family - both legs at one instant, or neither.

pvp_settle() re-runs lesson 10's fatal trade with every failure checked
BEFORE the first account moves: there is no instant at which one leg has
settled and the other has not, so the Herstatt loss goes to zero wherever
the failure lands. dvp_settle() shows the same promise for cash against
an asset, where one shared ledger makes atomicity free.
"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import ASSET, Bank, LedgerError, World

PRINCIPAL_USD = 1_000
PRINCIPAL_JPY = 150_000
PVP_MINUTE = 660          # the one shared instant at which both legs settle
FAILURE_MINUTES = (0, 300, 540, 660, 700, 900, 1439)  # 700 killed lesson 10


def build_zones() -> tuple[World, World]:
    """Lesson 10's two closed zones, bridged only by nostro deposits."""
    usd = World()
    alder = usd.admit(Bank("Alder"))
    alder.open_deposit("alder-fx-desk")
    alder.open_deposit("kiri-nostro")
    usd.endow("Alder", "alder-fx-desk", 2 * PRINCIPAL_USD)

    jpy = World()
    kiri = jpy.admit(Bank("Kiri"))
    kiri.open_deposit("kiri-fx-desk")
    kiri.open_deposit("alder-nostro")
    jpy.endow("Kiri", "kiri-fx-desk", 2 * PRINCIPAL_JPY)
    return usd, jpy


def pvp_settle(usd: World, jpy: World, kiri_failed: bool) -> bool:
    """Payment versus payment: all four account edits, or none of them.

    Returns True if the trade settled, False if it was refused whole.
    """
    # TODO(you): pvp_settle's all-or-nothing body.
    # The whole trick is ORDER: every way the trade can fail is checked
    # before the first account moves.
    # Validation prelude:
    #   1. if kiri_failed: return False - the trade is refused whole,
    #      and not one of the four edits happens.
    #   2. raise LedgerError if "alder-fx-desk" at Alder (usd world)
    #      holds less than PRINCIPAL_USD.
    #   3. raise LedgerError if "kiri-fx-desk" at Kiri (jpy world)
    #      holds less than PRINCIPAL_JPY.
    # Only then the four account edits: two balanced postings back to
    # back, nothing between them -
    #   usd: Alder posts ("alder-fx-desk", -PRINCIPAL_USD),
    #                    ("kiri-nostro", PRINCIPAL_USD)
    #   jpy: Kiri posts  ("kiri-fx-desk", -PRINCIPAL_JPY),
    #                    ("alder-nostro", PRINCIPAL_JPY)
    # Then assert_world() on both worlds and return True.
    raise NotImplementedError


def dvp_settle(bank: Bank, buyer: str, seller: str, cash: int, face: int) -> None:
    """Delivery versus payment on ONE ledger: one balanced posting, four legs.

    The cash moves between two deposit lines and the bond between two
    custody asset lines, all inside a single Ledger.post - which applies
    every leg together or raises and applies none. Atomicity is free on a
    shared ledger; PvP is hard precisely because no shared ledger spans
    two currencies.
    """
    bank.post(
        [(buyer, -cash), (seller, cash),
         (f"{seller}-bonds", -face), (f"{buyer}-bonds", face)],
        memo=f"DvP: {face} face {seller} -> {buyer} against {cash} cash")


def build_custody_bank() -> Bank:
    """One bank keeping both the cash accounts and the bond register."""
    world = World()
    alder = world.admit(Bank("Alder"))
    for name in ("alice", "bob"):
        alder.open_deposit(name)
        alder.open(f"{name}-bonds", ASSET)  # custody holdings, as asset lines
    world.endow("Alder", "alice", 1_000)
    world.endow("Alder", "bob", 100)
    # book bob's opening bond into custody against equity; module 4 builds
    # custody properly - this lesson only needs the bond ON the ledger
    alder.post([("bob-bonds", 500), ("equity", 500)], memo="bond into custody")
    return alder


if __name__ == "__main__":
    outcomes = set()
    for failure_minute in FAILURE_MINUTES:
        usd, jpy = build_zones()
        kiri_failed = failure_minute <= PVP_MINUTE   # dead at the instant
        settled = pvp_settle(usd, jpy, kiri_failed)
        outcomes.add(settled)

        dollars_moved = usd.banks["Alder"].balance("kiri-nostro")
        yen_moved = jpy.banks["Kiri"].balance("alder-nostro")
        assert (dollars_moved == PRINCIPAL_USD) == (yen_moved == PRINCIPAL_JPY), \
            "both or neither: there is no state where one leg settled alone"
        dollars_paid = 2 * PRINCIPAL_USD - usd.banks["Alder"].balance("alder-fx-desk")
        loss = dollars_paid - yen_moved * PRINCIPAL_USD // PRINCIPAL_JPY
        assert loss == 0, (
            "inject the failure anywhere on the clock: refused-whole keeps "
            "the dollars, settled-whole delivers the yen - the loss is zero "
            "in every case")
        verdict = "settled whole" if settled else "refused whole"
        note = "  (lesson 10 lost the principal here)" if failure_minute == 700 else ""
        print(f"failure at minute {failure_minute:>4}: {verdict} - loss 0{note}")
    assert outcomes == {True, False}, \
        "the sweep must land on both sides of the instant: some refusals, some settlements"

    # -- DvP: the same promise where one ledger holds both legs
    alder = build_custody_bank()
    dvp_settle(alder, "alice", "bob", 800, 500)
    assert alder.balance("alice") == 200 and alder.balance("bob") == 900, \
        "the cash moved: buyer paid, seller was paid"
    assert alder.balance("alice-bonds") == 500 and alder.balance("bob-bonds") == 0, \
        "the bond moved with it, in the same posting"
    try:
        dvp_settle(alder, "mallory", "alice", 800, 500)
        raise AssertionError("a DvP with a missing account must refuse")
    except LedgerError:
        pass
    assert alder.balance("alice") == 200 and alder.balance("alice-bonds") == 500, \
        "one bad leg voids all four: the failed DvP left every balance untouched"
    alder.assert_balanced()

    print("the versus family keeps one promise: both legs at one instant or "
          "neither leg at all - and the Herstatt loss is zero at every "
          "failure point")
