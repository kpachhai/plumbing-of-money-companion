"""Lesson 14: wallets - an overlay rides the rails, it does not replace them."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank, LedgerError

MEMBERS = ("ana", "ben", "chi", "dev", "eli")
PAYMENTS = [
    ("ana", "ben", 40),
    ("ben", "chi", 25),
    ("chi", "dev", 60),
    ("dev", "eli", 10),
    ("eli", "ana", 35),
]


class Wallet:
    """A closed-loop wallet: many members, ONE pooled bank account.

    The provider banks at a single bank, in one pooled deposit account.
    Members' stored balances live in the provider's own book - an overlay
    ledger sitting below the banking system. Only cash-in and cash-out
    touch the interbank rails; a member-to-member payment is a book
    transfer inside the pool, and no bank ledger moves at all.
    """

    def __init__(self, world: World, bank_name: str, pool: str):
        self.world = world
        self.bank_name = bank_name
        self.pool = pool
        self.members: dict[str, int] = {}

    def pool_balance(self) -> int:
        return self.world.banks[self.bank_name].balance(self.pool)

    def reconcile(self) -> None:
        """Stored balances are claims on the pool; the two must agree."""
        total = sum(self.members.values())
        if total != self.pool_balance():
            raise LedgerError(
                f"overlay out of square: members hold {total}, "
                f"the pool holds {self.pool_balance()}")

    def cash_in(self, member: str, from_bank: str, from_customer: str,
                amount: int) -> None:
        """Cash-in IS a rails payment: a customer account funds the pool."""
        self.world.submit(amount, from_bank, from_customer,
                          self.bank_name, self.pool)
        self.world.settle()
        self.members[member] = self.members.get(member, 0) + amount
        self.reconcile()

    def cash_out(self, member: str, to_bank: str, to_customer: str,
                 amount: int) -> None:
        """Cash-out IS a rails payment: the pool pays a customer account."""
        if self.members.get(member, 0) < amount:
            raise LedgerError(
                f"{member} holds {self.members.get(member, 0)}, "
                f"cannot cash out {amount}")
        self.world.submit(amount, self.bank_name, self.pool,
                          to_bank, to_customer)
        self.world.settle()
        self.members[member] -= amount
        self.reconcile()

    def pay(self, payer: str, payee: str, amount: int) -> None:
        """A wallet payment: a book transfer INSIDE the provider's account."""
        # TODO(you): the book-transfer step, entirely inside self.members:
        # 1. refuse with LedgerError if the payer's stored balance cannot
        #    cover the amount;
        # 2. move the amount from payer to payee in self.members (create
        #    the payee's entry at 0 if absent);
        # 3. assert self.pool_balance() did not change - the provider's
        #    bank account must not move for a member-to-member payment;
        # 4. self.reconcile() - stored balances must still sum to the pool.
        raise NotImplementedError


def interbank_settlements(world: World) -> int:
    """How many settled payments crossed the central bank."""
    return sum(1 for p in world.settled if p.payer_bank != p.payee_bank)


def demo() -> None:
    world = World()
    for name in ("Maple", "Ivy", "Acorn"):
        world.admit(Bank(name))
    world.banks["Maple"].open_deposit("pouch pool")
    for member in MEMBERS:
        world.banks["Ivy"].open_deposit(member)
        world.endow("Ivy", member, 200)
        world.banks["Acorn"].open_deposit(member + " shop")

    wallet = Wallet(world, "Maple", "pouch pool")
    for member in MEMBERS:
        wallet.cash_in(member, "Ivy", member, 100)
    print(f"cash-in: {interbank_settlements(world)} rails settlements funded the pool")

    before = interbank_settlements(world)
    for payer, payee, amount in PAYMENTS:
        wallet.pay(payer, payee, amount)
        print(f"wallet: {payer} pays {payee} {amount:3d} - entries land on "
              f"the provider's book only")
    wallet_rails = interbank_settlements(world) - before
    assert wallet_rails == 0, (
        "five wallet payments, zero interbank settlements: a book transfer "
        "never touches the rails")

    before = interbank_settlements(world)
    for payer, payee, amount in PAYMENTS:
        world.submit(amount, "Ivy", payer, "Acorn", payee + " shop")
        world.settle()
        print(f"card:   {payer} pays {payee} {amount:3d} - entries land on "
              f"Ivy, the central bank and Acorn")
    card_rails = interbank_settlements(world) - before
    assert card_rails == len(PAYMENTS), (
        "the same five payments as card payments settle across the central "
        "bank five times")

    before = interbank_settlements(world)
    wallet.cash_out("dev", "Ivy", "dev", wallet.members["dev"])
    assert interbank_settlements(world) - before == 1, (
        "leaving the wallet is a rails payment again: cash-out settles interbank")

    wallet.reconcile()
    world.assert_world()
    print(f"wallet payments: {len(PAYMENTS)}, interbank settlements: {wallet_rails}")
    print(f"card payments:   {len(PAYMENTS)}, interbank settlements: {card_rails}")
    print("the wallet is an overlay: its payments settle inside the provider's "
          "account, so always ask of any fintech - which rail settles this?")


if __name__ == "__main__":
    demo()
