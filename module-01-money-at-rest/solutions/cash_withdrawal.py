"""Lesson 6: where physical cash fits - a withdrawal, in double entry."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from miniledger import World, Bank, ASSET, LIABILITY

def withdraw(world: World, bank_name: str, customer: str, amount: int) -> None:
    """Deposit out, banknote out: the bank's sheet shrinks on BOTH sides,
    and the note in the pocket is the central bank's liability now."""
    bank = world.banks[bank_name]
    cb = world.central_bank
    bank.post([(customer, -amount), ("reserves", -amount)], memo="withdrawal")
    cb.post([(cb.line(bank_name), -amount), ("banknotes in circulation", amount)],
            memo="notes out")

if __name__ == "__main__":
    world = World()
    alder = world.admit(Bank("Alder"))
    alder.open_deposit("alice")
    world.endow("Alder", "alice", 500)
    cb = world.central_bank
    cb.open("banknotes in circulation", LIABILITY)
    alder.open("vault cash", ASSET)
    sheet_before = alder.totals()
    withdraw(world, "Alder", "alice", 120)
    assert alder.balance("alice") == 380
    assert cb.balance("banknotes in circulation") == 120
    assert alder.totals()["asset"] == sheet_before["asset"] - 120
    world.assert_world()
    print("withdrawal: the bank shrank both sides; the note is tier-1 money in a pocket")
