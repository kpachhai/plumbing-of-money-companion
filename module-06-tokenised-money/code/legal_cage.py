"""Lesson 3: the legal cage - where the reserves sit when the parent fails."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY, EQUITY

def build(segregated: bool) -> dict:
    """The same issuer twice: reserves in an SPV, or on the parent's books.

    The parent here is FAILING: it has burned through its capital and owes
    its trade creditors more than its operating assets can cover. That is
    the only scenario in which the cage matters.
    """
    parent = Ledger("parent company")
    parent.open("operating cash", ASSET)
    parent.open("trade creditors", LIABILITY)
    parent.open("equity", EQUITY)
    parent.post([("operating cash", 50), ("trade creditors", 400), ("equity", -350)],
                memo="a business that has lost its capital")
    if segregated:
        spv = Ledger("bankruptcy-remote SPV")
        spv.open("reserves", ASSET)
        spv.open("tokens outstanding", LIABILITY)
        spv.post([("reserves", 1_000), ("tokens outstanding", 1_000)], memo="reserves")
        return {"parent": parent, "reserves_book": spv}
    parent.open("reserves", ASSET)
    parent.open("tokens outstanding", LIABILITY)
    parent.post([("reserves", 1_000), ("tokens outstanding", 1_000)], memo="reserves")
    return {"parent": parent, "reserves_book": parent}

def recovery_per_token(books: dict, segregated: bool) -> float:
    """The parent fails owing its trade creditors. What does a holder get?"""
    # TODO(you): if the reserves are segregated, they back the tokens alone, so
    # holders recover 1.0 per token whatever the parent owes. If they are
    # commingled, ALL the parent's assets (reserves plus operating cash) are
    # shared across ALL its liabilities (tokens plus trade creditors), so
    # recovery is total assets divided by total liabilities.
    raise NotImplementedError

if __name__ == "__main__":
    caged = recovery_per_token(build(True), True)
    commingled = recovery_per_token(build(False), False)
    assert caged == 1.0, "segregated reserves are not the parent's to lose"
    assert commingled < 1.0, "commingled reserves are shared with other creditors"
    assert abs(commingled - 1050 / 1400) < 1e-9, commingled
    print(f"reserves in a bankruptcy-remote SPV: holders recover {caged:.2f} per token")
    print(f"reserves on the parent's own books:  holders recover {commingled:.2f} per token")
    print("the cage is not paperwork: it decides whether a token holder owns segregated "
          "assets or is one more creditor in the queue")
