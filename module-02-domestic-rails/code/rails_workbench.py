"""Lesson 1: the rails map - one workbench, one seeded day of payments."""

import json
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from miniledger import Bank, World

BANKS = ("Alder", "Birch", "Cedar", "Dogwood", "Elm", "Fir")
CUSTOMERS_PER_BANK = 5
PAYMENT_COUNT = 300


def customers_of(bank_name: str) -> list[str]:
    """The five deposit holders each bank serves, named deterministically."""
    return [f"{bank_name.lower()}-c{i}" for i in range(1, CUSTOMERS_PER_BANK + 1)]


def sanity_payment() -> None:
    """One interbank payment across both tiers: the workbench is sound."""
    world = World()
    for name in ("Alder", "Birch"):
        world.admit(Bank(name))
    world.banks["Alder"].open_deposit("alice")
    world.banks["Birch"].open_deposit("bob")
    world.endow("Alder", "alice", 300)
    world.endow("Birch", "bob", 100)
    world.submit(120, "Alder", "alice", "Birch", "bob")
    assert world.settle() == 1, "the sanity payment must settle"
    assert world.banks["Birch"].balance("bob") == 220, \
        "settlement credits the payee's deposit"
    assert world.banks["Alder"].balance("reserves") == 180, \
        "a cross-bank payment moves reserves at the central bank too"
    world.assert_world()
    print("sanity: one cross-bank payment settled across both tiers")


def generate_fixture() -> dict:
    """The module fixture: 300 seeded payments among six banks over one day."""
    # TODO(you): with rng = random.Random(7), draw PAYMENT_COUNT payments.
    # Draw order matters - the whole module replays this exact day, so a
    # faithful implementation reproduces it byte for byte. Per payment,
    # in this order:
    #   minute      rng.randint(0, 1439)                 - when it arrives
    #   payer_bank  rng.choice(BANKS)
    #   payer       rng.choice(customers_of(payer_bank))
    #   payee_bank  rng.choice([b for b in BANKS if b != payer_bank])
    #   payee       rng.choice(customers_of(payee_bank))
    #   amount      rng.randint(10, 500)
    # Collect dicts with exactly those six keys, sort the list by "minute"
    # (Python's sort is stable, so ties keep draw order), then number them
    # with "id" 1..300 in sorted order and return
    # {"banks": list(BANKS), "payments": [the dicts, "id" first]}.
    raise NotImplementedError


def load_fixture() -> dict:
    """Read the module fixture written next to this file."""
    path = pathlib.Path(__file__).resolve().parent / "fixture_day.json"
    if not path.exists():
        raise SystemExit("no fixture_day.json here - run rails_workbench.py first")
    return json.loads(path.read_text())


if __name__ == "__main__":
    sanity_payment()
    fixture = generate_fixture()
    payments = fixture["payments"]
    assert len(payments) == PAYMENT_COUNT, \
        "the day is exactly 300 payments - every later lesson replays this set"
    assert generate_fixture() == fixture, \
        "seeded randomness: the same day on every run, on every machine"
    assert all(p["payer_bank"] != p["payee_bank"] for p in payments), \
        "every fixture payment crosses banks - rails are interbank plumbing"
    assert all(0 <= p["minute"] <= 1439 for p in payments), \
        "a day is 1440 minutes; nothing arrives outside it"
    assert all(10 <= p["amount"] <= 500 for p in payments), \
        "everyday amounts: rails are sized by their traffic, not by one payment"
    minutes = [p["minute"] for p in payments]
    assert minutes == sorted(minutes), \
        "the fixture replays in arrival order, morning to midnight"
    (HERE / "fixture_day.json").write_text(json.dumps(fixture, indent=1) + "\n")
    total = sum(p["amount"] for p in payments)
    print(f"fixture written: {len(payments)} payments, total value {total}, "
          f"{len(fixture['banks'])} banks - one day that every rail in this "
          f"module will replay")
