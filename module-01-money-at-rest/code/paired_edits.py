"""Lesson 2: money is a list; a payment is paired edits to the list."""

balances = {"alice": 500, "bob": 200}

def pay(payer: str, payee: str, amount: int) -> None:
    # TODO(you): two edits or none. Refuse (raise ValueError) BEFORE touching
    # anything if the payer cannot cover the amount; otherwise debit payer
    # and credit payee. No half-states, whatever order you edit in.
    raise NotImplementedError

if __name__ == "__main__":
    total_before = sum(balances.values())
    pay("alice", "bob", 100)
    assert balances == {"alice": 400, "bob": 300}
    assert sum(balances.values()) == total_before, "conservation"
    try:
        pay("alice", "bob", 10_000)
    except ValueError as e:
        print(f"refused: {e}")
    else:
        raise AssertionError("an overdraft must refuse, not proceed")
    print("paired edits, conserved total, refusal before any edit")
