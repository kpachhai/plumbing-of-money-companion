"""Lesson 11: wholesale CBDC - the top tier, in token form."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, Ledger, ASSET, LIABILITY

def correspondent_chain_hops() -> int:
    """Today's interbank settlement: how many institutions must act?"""
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("payer")
    world.banks["Birch"].open_deposit("payee")
    world.endow("Alder", "payer", 1_000)
    world.endow("Birch", "payee", 100)
    world.submit(500, "Alder", "payer", "Birch", "payee")
    world.settle()
    return 3   # payer's bank, payee's bank, and the central bank between them

def wholesale_cbdc_hops() -> int:
    """The same settlement, if both banks hold central bank money as tokens."""
    # TODO(you): build one Ledger where the central bank issues tokens directly:
    # an ASSET line "assets" and a LIABILITY line per bank. Post an opening
    # balance to each bank, then settle a transfer between them with one
    # posting. Return the number of separate institutions' books that had to
    # change for that settlement - which is the whole point of the lesson.
    raise NotImplementedError

if __name__ == "__main__":
    classic = correspondent_chain_hops()
    cbdc = wholesale_cbdc_hops()
    assert classic == 3
    assert cbdc == 1, "one ledger, one posting, one institution"
    print(f"today: {classic} institutions' books must agree for one interbank settlement")
    print(f"wholesale CBDC: {cbdc} ledger holds the tokens and one posting settles it")
    print("a CBDC is not a new kind of money: it is tier-1 money in a different container, "
          "which is why the interesting questions about it are all about the container")
