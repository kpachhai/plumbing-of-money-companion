"""Lesson 2: clearing agrees who owes what; settlement is the ledger commit."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Bank, LedgerError, World


class ClearedQueue:
    """Holds payments as 'cleared': validated and netted-ready, no money moved.

    Clearing is the agreement phase every rail has somewhere: obligations are
    checked and totted up, but not one ledger line changes. Only commit()
    hands the batch to the world's submit/settle machinery, and only then
    does settlement make the obligations final.
    """

    def __init__(self, world: World):
        self.world = world
        self.cleared: list[dict] = []

    def clear(self, amount: int, payer_bank: str, payer: str,
              payee_bank: str, payee: str) -> dict:
        """Validate as submit would - but record a promise, touch no balance."""
        if amount <= 0:
            raise LedgerError("a payment moves a positive amount")
        if payee not in self.world.banks[payee_bank].accounts:
            raise LedgerError(
                f"REFUSED in clearing: no account {payee!r} at {payee_bank}")
        pending = sum(p["amount"] for p in self.cleared
                      if p["payer_bank"] == payer_bank and p["payer"] == payer)
        if self.world.banks[payer_bank].balance(payer) < amount + pending:
            raise LedgerError(
                f"REFUSED in clearing: {payer} at {payer_bank} cannot cover "
                f"{amount} on top of {pending} already cleared")
        payment = {"amount": amount, "payer_bank": payer_bank, "payer": payer,
                   "payee_bank": payee_bank, "payee": payee, "status": "cleared"}
        self.cleared.append(payment)
        return payment

    def net_positions(self) -> dict[str, int]:
        """Clearing's product: each bank's net obligation, computed off-ledger."""
        net = {name: 0 for name in self.world.banks}
        for p in self.cleared:
            net[p["payer_bank"]] -= p["amount"]
            net[p["payee_bank"]] += p["amount"]
        return net

    def commit(self) -> int:
        """Settlement at last: push every cleared payment through the ledger."""
        # TODO(you): the commit that turns agreement into finality.
        # world.submit(...) each cleared payment (amount first, then payer
        # bank, payer, payee bank, payee), then ONE world.settle() for the
        # whole batch - gross and in cleared order here; lesson 7's batch
        # rail will settle the net positions instead. Mark every payment's
        # status "final", empty self.cleared, and return settle()'s count.
        raise NotImplementedError


TEN_PAYMENTS = [
    (100, "Alder", "alice", "Birch", "bob"),
    (80, "Birch", "bob", "Cedar", "cara"),
    (60, "Cedar", "cara", "Alder", "alice"),
    (40, "Alder", "alice", "Cedar", "cara"),
    (90, "Birch", "bob", "Alder", "alice"),
    (70, "Cedar", "cara", "Birch", "bob"),
    (30, "Alder", "alice", "Birch", "bob"),
    (50, "Birch", "bob", "Cedar", "cara"),
    (20, "Cedar", "cara", "Alder", "alice"),
    (10, "Alder", "alice", "Cedar", "cara"),
]


def demo() -> None:
    world = World()
    homes = {"alice": "Alder", "bob": "Birch", "cara": "Cedar"}
    for name in ("Alder", "Birch", "Cedar"):
        world.admit(Bank(name))
    for customer, bank_name in homes.items():
        world.banks[bank_name].open_deposit(customer)
        world.endow(bank_name, customer, 1000)

    queue = ClearedQueue(world)
    before = {(bank.name, acct): bank.balance(acct)
              for bank in world.banks.values() for acct in bank.accounts}
    for payment in TEN_PAYMENTS:
        queue.clear(*payment)

    assert len(queue.cleared) == 10, "all ten payments cleared"
    for (bank_name, acct), balance in before.items():
        assert world.banks[bank_name].balance(acct) == balance, \
            "cleared is not settled: no ledger line moves before commit"
    assert not world.queue and not world.settled, \
        "clearing happens beside the ledger - the world has not even been asked"
    print("cleared: ten payments agreed, zero balances moved")
    for bank_name, net in queue.net_positions().items():
        print(f"  net position {bank_name:6s} {net:+d}")

    settled = queue.commit()
    assert settled == 10, "commit hands the whole batch to settlement at once"
    assert not queue.cleared, "a committed batch leaves the cleared queue empty"
    assert world.banks["Alder"].balance("alice") == 990
    assert world.banks["Birch"].balance("bob") == 980
    assert world.banks["Cedar"].balance("cara") == 1030, \
        "settled balances land exactly where the net positions promised"
    world.assert_world()
    print("clearing agreed who owes what; only the settlement commit moved money")


if __name__ == "__main__":
    demo()
