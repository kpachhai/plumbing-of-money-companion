"""Lesson 17: four kinds of digital money, and whose promise each one is."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Ledger, ASSET, LIABILITY

def mint_all() -> dict:
    """One holder, four tokens, four different institutions behind them."""
    books = {}

    issuer = Ledger("stablecoin issuer")
    issuer.open("reserve assets", ASSET)
    issuer.open("holder", LIABILITY)
    issuer.post([("reserve assets", 100), ("holder", 100)], memo="stablecoin")
    books["stablecoin"] = issuer

    bank = Ledger("commercial bank")
    bank.open("loans and reserves", ASSET)
    bank.open("holder", LIABILITY)
    bank.post([("loans and reserves", 100), ("holder", 100)], memo="tokenised deposit")
    books["tokenised deposit"] = bank

    company = Ledger("corporate treasury")
    company.open("cash at bank", ASSET)
    company.open("holder", LIABILITY)
    company.post([("cash at bank", 100), ("holder", 100)], memo="tokenised corporate cash")
    books["tokenised corporate cash"] = company

    central = Ledger("central bank")
    central.open("government securities", ASSET)
    central.open("holder", LIABILITY)
    central.post([("government securities", 100), ("holder", 100)], memo="CBDC")
    books["CBDC"] = central
    return books

def whose_liability(books: dict) -> dict:
    """For each token, name the institution whose failure the holder is exposed to."""
    # TODO(you): each ledger is named after the institution that issued the
    # token, and the holder's balance is that institution's liability.
    # Return {token name: institution name}.
    raise NotImplementedError

TIER = {"CBDC": "tier one", "tokenised deposit": "tier two",
        "stablecoin": "outside the tiers", "tokenised corporate cash": "outside the tiers"}

if __name__ == "__main__":
    books = mint_all()
    exposure = whose_liability(books)
    for token in ("CBDC", "tokenised deposit", "stablecoin", "tokenised corporate cash"):
        print(f"  {token:>26}: a liability of {exposure[token]:<22} ({TIER[token]})")

    assert len(set(exposure.values())) == 4, "four tokens, four different issuers"
    assert exposure["CBDC"] == "central bank"
    assert exposure["tokenised deposit"] == "commercial bank"
    assert all(book.balance("holder") == 100 for book in books.values()), \
        "the holder has a hundred of each, and they are not the same hundred"
    assert len({TIER[t] for t in TIER}) == 3, "but only three places on the map"
    print("identical balances, identical rails, four different answers to the only "
          "question module 1 ever asked: if this institution fails tonight, what "
          "exactly do you hold?")
