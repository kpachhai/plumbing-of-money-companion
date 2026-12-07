"""miniledger v1: a small double-entry, two-tier ledger.

The teaching artefact this course builds in module 1 and imports ever after.
Deliberately small enough to read whole, standard library only. Later modules
extend it by wrapping or subclassing; nothing edits this file in place.

The rules it enforces are the module's lessons, executable:

- every posting has balanced legs (module 1, lesson 3);
- every ledger's balance sheet balances after every posting (lesson 4);
- loans create deposits, and endowment is the central bank's act (lessons 9-10);
- an interbank payment settles in reserves across the central bank (lesson 8);
- a payment is submitted, validated and settled - and can be refused (lesson 7).
"""
from __future__ import annotations

ASSET = "asset"
LIABILITY = "liability"
EQUITY = "equity"
KINDS = (ASSET, LIABILITY, EQUITY)


class LedgerError(Exception):
    """Loud failure: every rule violation raises, none is swallowed."""


class Account:
    """One line on a ledger: a name, a kind, a balance."""

    def __init__(self, name: str, kind: str):
        if kind not in KINDS:
            raise LedgerError(f"unknown account kind {kind!r}")
        self.name = name
        self.kind = kind
        self.balance = 0

    def __repr__(self) -> str:
        return f"Account({self.name!r}, {self.kind}, {self.balance})"


class Ledger:
    """One institution's books: typed accounts and balanced postings.

    A posting is a list of (account_name, delta) legs applied atomically.
    A positive delta increases the account's balance, whatever its kind.
    Balanced means: across the posting, the change in assets equals the
    change in liabilities plus the change in equity - so the balance sheet
    cannot help but balance afterwards. It is re-asserted anyway; belt and
    braces is what a ledger is for.
    """

    def __init__(self, name: str):
        self.name = name
        self.accounts: dict[str, Account] = {}

    def open(self, name: str, kind: str) -> Account:
        if name in self.accounts:
            raise LedgerError(f"{self.name}: account {name!r} already exists")
        account = Account(name, kind)
        self.accounts[name] = account
        return account

    def balance(self, name: str) -> int:
        return self.accounts[name].balance

    def totals(self) -> dict[str, int]:
        out = {ASSET: 0, LIABILITY: 0, EQUITY: 0}
        for account in self.accounts.values():
            out[account.kind] += account.balance
        return out

    def assert_balanced(self) -> None:
        t = self.totals()
        if t[ASSET] != t[LIABILITY] + t[EQUITY]:
            raise LedgerError(
                f"{self.name}: balance sheet broken: assets {t[ASSET]} != "
                f"liabilities {t[LIABILITY]} + equity {t[EQUITY]}"
            )

    def post(self, entries: list[tuple[str, int]], memo: str = "") -> None:
        """Apply one balanced posting atomically, then re-assert the sheet."""
        delta = {ASSET: 0, LIABILITY: 0, EQUITY: 0}
        for name, amount in entries:
            if name not in self.accounts:
                raise LedgerError(f"{self.name}: no account {name!r}")
            delta[self.accounts[name].kind] += amount
        if delta[ASSET] != delta[LIABILITY] + delta[EQUITY]:
            raise LedgerError(
                f"{self.name}: unbalanced posting {memo or entries!r}: "
                f"dAssets {delta[ASSET]} != dLiabilities {delta[LIABILITY]} "
                f"+ dEquity {delta[EQUITY]}"
            )
        for name, amount in entries:
            self.accounts[name].balance += amount
        self.assert_balanced()


class Bank(Ledger):
    """A commercial bank: reserves and loans among the assets, deposits its IOUs."""

    def __init__(self, name: str):
        super().__init__(name)
        self.open("reserves", ASSET)
        self.open("loans", ASSET)
        self.open("equity", EQUITY)

    def open_deposit(self, customer: str) -> None:
        """A customer account is the bank's IOU: a liability line, opened empty.

        Money reaches it three ways only: a payment settles in (World.settle),
        the bank lends (lend - a deposit conjured against a loan asset), or the
        world endows it at setup (World.endow - the central bank's act).
        """
        self.open(customer, LIABILITY)

    def lend(self, borrower: str, amount: int) -> None:
        """Loans create deposits: both sides of the bank's sheet grow at once.

        No reserves move. That is not a shortcut in the toy; it is how bank
        lending works, and lesson 9 is the walk through why.
        """
        if amount <= 0:
            raise LedgerError("a loan is a positive amount")
        self.post([("loans", amount), (borrower, amount)], memo=f"lend to {borrower}")


class CentralBank(Ledger):
    """Tier 1: the banks' bank. Member reserve balances are ITS liabilities."""

    def __init__(self, name: str = "central bank"):
        super().__init__(name)
        self.open("assets", ASSET)

    def line(self, bank_name: str) -> str:
        return f"{bank_name} reserves"


class Payment:
    """A submitted-but-unsettled payment: a promise in motion, not yet a fact."""

    def __init__(self, pid: int, amount: int, payer_bank: str, payer: str,
                 payee_bank: str, payee: str):
        self.id = pid
        self.amount = amount
        self.payer_bank = payer_bank
        self.payer = payer
        self.payee_bank = payee_bank
        self.payee = payee
        self.status = "submitted"


class World:
    """The two-tier system: one central bank, member banks, one payment API.

    submit() validates and queues; settle() applies every queued payment
    atomically, oldest first, re-checking the world invariants after each.
    A payment that fails validation is REFUSED with a raise, never
    half-applied: module 0's toy could only witness payments, and this is
    the hardening it promised.
    """

    def __init__(self):
        self.central_bank = CentralBank()
        self.banks: dict[str, Bank] = {}
        self.queue: list[Payment] = []
        self.settled: list[Payment] = []
        self._next_id = 1

    def admit(self, bank: Bank) -> Bank:
        """Register a bank and give it a reserve line at the central bank."""
        if bank.name in self.banks:
            raise LedgerError(f"bank {bank.name!r} already admitted")
        self.banks[bank.name] = bank
        self.central_bank.open(self.central_bank.line(bank.name), LIABILITY)
        return bank

    def endow(self, bank_name: str, customer: str, amount: int) -> None:
        """Give a customer an opening balance, honestly: fresh reserves from
        the central bank fund the deposit, on both tiers at once. Lesson 10
        names the real-world operation this mirrors.
        """
        if amount <= 0:
            raise LedgerError("an endowment is a positive amount")
        bank = self.banks[bank_name]
        self.central_bank.post(
            [("assets", amount), (self.central_bank.line(bank_name), amount)],
            memo=f"endow {customer} at {bank_name}",
        )
        bank.post([("reserves", amount), (customer, amount)], memo=f"endow {customer}")
        self.assert_world()

    # -- invariants ---------------------------------------------------------
    def total_reserves(self) -> int:
        return sum(b.balance("reserves") for b in self.banks.values())

    def assert_world(self) -> None:
        """Every sheet balances, and the two tiers agree line by line."""
        self.central_bank.assert_balanced()
        for bank in self.banks.values():
            bank.assert_balanced()
            mirror = self.central_bank.balance(self.central_bank.line(bank.name))
            if mirror != bank.balance("reserves"):
                raise LedgerError(
                    f"tier mismatch: {bank.name} carries reserves "
                    f"{bank.balance('reserves')} but the central bank's line says {mirror}"
                )

    # -- the two-phase API --------------------------------------------------
    def submit(self, amount: int, payer_bank: str, payer: str,
               payee_bank: str, payee: str) -> Payment:
        """Validate and queue. Refusal happens here, before anything moves."""
        if amount <= 0:
            raise LedgerError("a payment moves a positive amount")
        bank = self.banks[payer_bank]
        if payee not in self.banks[payee_bank].accounts:
            raise LedgerError(f"REFUSED: no account {payee!r} at {payee_bank}")
        pending = sum(
            p.amount for p in self.queue
            if p.payer_bank == payer_bank and p.payer == payer
        )
        if bank.balance(payer) < amount + pending:
            raise LedgerError(
                f"REFUSED: {payer} at {payer_bank} holds {bank.balance(payer)}, "
                f"owes {pending} from the queue, cannot cover {amount}"
            )
        payment = Payment(self._next_id, amount, payer_bank, payer, payee_bank, payee)
        self._next_id += 1
        self.queue.append(payment)
        return payment

    def settle(self) -> int:
        """Apply the queue in order. Returns how many payments became final."""
        count = 0
        while self.queue:
            p = self.queue.pop(0)
            payer_bank = self.banks[p.payer_bank]
            if p.payer_bank == p.payee_bank:
                payer_bank.post(
                    [(p.payer, -p.amount), (p.payee, p.amount)],
                    memo=f"payment {p.id}",
                )
            else:
                payee_bank = self.banks[p.payee_bank]
                payer_bank.post(
                    [(p.payer, -p.amount), ("reserves", -p.amount)],
                    memo=f"payment {p.id} payer leg",
                )
                payee_bank.post(
                    [("reserves", p.amount), (p.payee, p.amount)],
                    memo=f"payment {p.id} payee leg",
                )
                self.central_bank.post(
                    [
                        (self.central_bank.line(p.payer_bank), -p.amount),
                        (self.central_bank.line(p.payee_bank), p.amount),
                    ],
                    memo=f"payment {p.id} reserve leg",
                )
            p.status = "final"
            self.settled.append(p)
            self.assert_world()
            count += 1
        return count
