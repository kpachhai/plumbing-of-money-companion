"""A goldsmith's vault as a ledger; receipts as circulating claims."""

VAULT = {"bar-001": "in vault", "bar-002": "in vault"}
RECEIPTS = {"R-17": {"claim_on": "bar-001", "owner": "Mrs Price", "history": ["Mrs Price"]}}

def transfer(receipt_id: str, new_owner: str) -> None:
    # TODO(you): move ownership of the RECEIPT (update owner, append to
    # history). Do not touch VAULT: that is the whole point.
    raise NotImplementedError

if __name__ == "__main__":
    vault_before = dict(VAULT)
    transfer("R-17", "Mr Fell")      # pays her landlord
    transfer("R-17", "Widow Osei")   # who pays the vintner
    transfer("R-17", "Mr Cade")      # who pays his tailor
    r = RECEIPTS["R-17"]
    assert VAULT == vault_before, "the gold must never move"
    assert r["owner"] == "Mr Cade" and len(r["history"]) == 4
    print(" -> ".join(r["history"]))
    print(f"ownership moved {len(r['history']) - 1} times; vault unchanged: {VAULT == vault_before}")
