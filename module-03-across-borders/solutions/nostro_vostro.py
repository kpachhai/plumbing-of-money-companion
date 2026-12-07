"""Lesson 4: nostro and vostro - one account, two books, one balance.

The account Alder holds at Kiri appears on both banks' ledgers. Alder calls
it "our account at Kiri" - the nostro, an asset. Kiri calls it "Alder's
account with us" - the vostro, a liability. Two names, two books, one
balance, and it must mirror exactly: the same check module 1's World runs
between a bank's reserves and the central bank's matching line, now
stretched across a border. Amounts are dollar-equivalent units.
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import ASSET, LIABILITY, Bank, LedgerError, World

PREFUND = 150_000
TRANSFERS = 50
NOSTRO = "due from Kiri"   # Alder's name for it: our account at Kiri, an asset
VOSTRO = "alder"           # Kiri's name for it: Alder's account with us, a liability


def build_zones() -> tuple[World, World]:
    """Two zones, and the one relationship recorded on both sets of books."""
    usd = World()
    alder = usd.admit(Bank("Alder"))
    alder.open_deposit("ann")
    usd.endow("Alder", "ann", 200_000)
    # Alder's view of the relationship: an asset line, money Kiri owes us.
    # In reality Alder buys the opening yen with dollars; lessons 7 and 8
    # price that trade. Here the opening position arrives against equity so
    # the mirror itself can be the whole subject.
    alder.open(NOSTRO, ASSET)
    alder.post([(NOSTRO, PREFUND), ("equity", PREFUND)],
               memo="opening nostro position, funded at par")

    jpy = World()
    kiri = jpy.admit(Bank("Kiri"))
    kiri.open_deposit("hana")
    jpy.endow("Kiri", "hana", 200_000)
    # Kiri's view of the SAME relationship: a deposit like any customer's.
    kiri.open_deposit(VOSTRO)
    jpy.endow("Kiri", VOSTRO, PREFUND)
    return usd, jpy


def assert_mirror(alder: Bank, kiri: Bank) -> None:
    """The two views of the one account must agree, to the unit, always.

    Module 1's World.assert_world runs this check between each bank's
    reserves and the central bank's matching line. This is the same check
    reaching across a border: one bank's asset against the other bank's
    liability. Raises LedgerError on mismatch.
    """
    ours = alder.balance(NOSTRO)
    theirs = kiri.balance(VOSTRO)
    if ours != theirs:
        raise LedgerError(
            f"mirror mismatch: Alder's books say due from Kiri = {ours}, "
            f"Kiri's books say Alder's account = {theirs}")


def outbound(usd: World, jpy: World, amount: int) -> None:
    """ann pays hana: the shared account drains, seen from both sides at once."""
    usd.banks["Alder"].post([("ann", -amount), (NOSTRO, -amount)],
                            memo="outbound: customer down, due-from down")
    jpy.banks["Kiri"].post([(VOSTRO, -amount), ("hana", amount)],
                           memo="outbound: Alder's account down, hana up")


def inbound(usd: World, jpy: World, amount: int) -> None:
    """hana pays ann: the shared account refills, seen from both sides at once."""
    jpy.banks["Kiri"].post([("hana", -amount), (VOSTRO, amount)],
                           memo="inbound: hana down, Alder's account up")
    usd.banks["Alder"].post([(NOSTRO, amount), ("ann", amount)],
                            memo="inbound: due-from up, customer up")


def sheet_neutral_forgery(kiri: Bank, amount: int) -> None:
    """A posting only the mirror can catch.

    Kiri moves value out of Alder's account with no instruction from Alder.
    Kiri's own sheet stays perfectly balanced - two liabilities, net zero -
    so assert_balanced sails through. Only the other set of books knows.
    """
    kiri.post([(VOSTRO, -amount), ("hana", amount)],
              memo="no instruction: value walks out of Alder's account")


if __name__ == "__main__":
    usd, jpy = build_zones()
    alder, kiri = usd.banks["Alder"], jpy.banks["Kiri"]

    assert alder.accounts[NOSTRO].kind == ASSET, \
        "on Alder's books the account is an asset: money someone owes us"
    assert kiri.accounts[VOSTRO].kind == LIABILITY, \
        "on Kiri's books the SAME account is a liability: money we owe someone"
    assert_mirror(alder, kiri)
    print(f"one account, two names: Alder's asset '{NOSTRO}' = "
          f"{alder.balance(NOSTRO)}, Kiri's liability '{VOSTRO}' = "
          f"{kiri.balance(VOSTRO)}")

    rng = random.Random(11)
    outbound_total = inbound_total = 0
    for _ in range(TRANSFERS):
        amount = rng.randint(100, 3000)
        if rng.random() < 0.5:
            outbound(usd, jpy, amount)
            outbound_total += amount
        else:
            inbound(usd, jpy, amount)
            inbound_total += amount
        usd.assert_world()
        jpy.assert_world()
        assert_mirror(alder, kiri)
    assert alder.balance(NOSTRO) == kiri.balance(VOSTRO) \
        == PREFUND - outbound_total + inbound_total, \
        "arithmetic check: the shared balance is prefund - out + in"
    print(f"{TRANSFERS} seeded transfers ({outbound_total} out, "
          f"{inbound_total} in): the mirror held after every posting")

    # Now break it, deliberately, in the only way a balanced sheet allows.
    sheet_neutral_forgery(kiri, 500)
    kiri.assert_balanced()   # Kiri's own sheet cannot see the problem
    jpy.assert_world()       # neither can Kiri's whole zone
    try:
        assert_mirror(alder, kiri)
    except LedgerError as caught:
        print(f"forgery caught: {caught}")
    else:
        raise AssertionError("the mirror check must catch what no single sheet can")

    print("a nostro-vostro pair is one balance kept on two books; each sheet "
          "can balance while lying, and only reconciling the two views - "
          "module 1's tier mirror stretched across a border - tells the truth")
