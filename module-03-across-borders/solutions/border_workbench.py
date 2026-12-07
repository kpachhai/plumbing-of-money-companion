"""Lesson 1: crossing the border - two closed worlds and one seeded wishlist.

Two Worlds, one per currency zone, each with its own central bank. Amounts
throughout are dollar-equivalent units; the currency toll (the FX spread)
is priced later in the module. This file is the module workbench: it proves
each zone works domestically, proves nothing connects them, and writes the
fixture of 40 cross-border payment intents the rest of the module replays.
"""

import json
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Bank, World

HERE = pathlib.Path(__file__).resolve().parent

ZONES = {
    "dollar": ("Alder", "Birch"),
    "yen": ("Kiri", "Matsu"),
}
CUSTOMERS_PER_BANK = 3
INTENT_COUNT = 40
ENDOWMENT = 20_000


def customers_of(bank_name: str) -> list[str]:
    """The three deposit holders each bank serves, named deterministically."""
    return [f"{bank_name.lower()}-c{i}" for i in range(1, CUSTOMERS_PER_BANK + 1)]


def build_zone(zone: str) -> World:
    """One closed currency zone: its own central bank, banks and customers."""
    world = World()
    for bank_name in ZONES[zone]:
        bank = world.admit(Bank(bank_name))
        for customer in customers_of(bank_name):
            bank.open_deposit(customer)
            world.endow(bank_name, customer, ENDOWMENT)
    world.assert_world()
    return world


def sanity_domestic(world: World, zone: str) -> None:
    """One interbank payment inside the zone: module 2's plumbing still works."""
    payer_bank, payee_bank = ZONES[zone]
    payer = customers_of(payer_bank)[0]
    payee = customers_of(payee_bank)[0]
    world.submit(250, payer_bank, payer, payee_bank, payee)
    assert world.settle() == 1, "the domestic sanity payment must settle"
    assert world.banks[payee_bank].balance(payee) == ENDOWMENT + 250, \
        "settlement credits the payee's deposit, same as it did all module 2"
    world.assert_world()
    print(f"sanity: a domestic payment settles inside the {zone} zone")


def prove_no_bridge(usd: World, jpy: World) -> None:
    """A cross-zone submit fails in both directions: the Worlds share nothing."""
    for world, payer_bank, payer, payee_bank, payee in (
            (usd, "Alder", "alder-c1", "Kiri", "kiri-c1"),
            (jpy, "Kiri", "kiri-c1", "Alder", "alder-c1")):
        try:
            world.submit(500, payer_bank, payer, payee_bank, payee)
        except KeyError:
            continue  # the payee's bank does not exist in this World - good
        raise AssertionError(
            f"{payer_bank} -> {payee_bank} must fail: no ledger spans the border")
    print("sanity: neither zone can even name a bank in the other - "
          "no account bridges them")


def generate_fixture() -> dict:
    """The module fixture: 40 seeded cross-border intents over one day.

    Draw order matters for reproducibility - per intent, in this order:
    minute, payer zone, payer bank, payer, payee bank (in the other zone),
    payee, amount. They are intents, not payments: nothing here can settle
    them yet.
    """
    rng = random.Random(11)
    drawn = []
    for _ in range(INTENT_COUNT):
        minute = rng.randint(0, 1439)
        payer_zone = rng.choice(("dollar", "yen"))
        payee_zone = "yen" if payer_zone == "dollar" else "dollar"
        payer_bank = rng.choice(ZONES[payer_zone])
        payer = rng.choice(customers_of(payer_bank))
        payee_bank = rng.choice(ZONES[payee_zone])
        payee = rng.choice(customers_of(payee_bank))
        amount = rng.randint(100, 5000)
        drawn.append({"minute": minute, "payer_zone": payer_zone,
                      "payer_bank": payer_bank, "payer": payer,
                      "payee_zone": payee_zone, "payee_bank": payee_bank,
                      "payee": payee, "amount": amount})
    drawn.sort(key=lambda p: p["minute"])
    intents = [{"id": i, **p} for i, p in enumerate(drawn, start=1)]
    return {"zones": {zone: list(banks) for zone, banks in ZONES.items()},
            "intents": intents}


def load_fixture() -> dict:
    """Read the module fixture written next to this file."""
    path = HERE / "fixture_border.json"
    if not path.exists():
        raise SystemExit("no fixture_border.json here - run border_workbench.py first")
    return json.loads(path.read_text())


if __name__ == "__main__":
    usd = build_zone("dollar")
    jpy = build_zone("yen")
    assert not set(usd.banks) & set(jpy.banks), \
        "the zones share no bank: each World is a closed country"
    sanity_domestic(usd, "dollar")
    sanity_domestic(jpy, "yen")
    prove_no_bridge(usd, jpy)

    fixture = generate_fixture()
    intents = fixture["intents"]
    assert len(intents) == INTENT_COUNT, \
        "the fixture is exactly 40 intents - every later lesson replays this set"
    assert generate_fixture() == fixture, \
        "seeded randomness: the same intents on every run, on every machine"
    assert all(i["payer_zone"] != i["payee_zone"] for i in intents), \
        "every intent crosses the border - domestic traffic was module 2's job"
    assert all(0 <= i["minute"] <= 1439 for i in intents), \
        "a day is 1440 minutes; nothing is asked for outside it"
    assert all(100 <= i["amount"] <= 5000 for i in intents), \
        "remittance-sized amounts, in dollar-equivalent units"
    minutes = [i["minute"] for i in intents]
    assert minutes == sorted(minutes), \
        "the fixture replays in arrival order, morning to midnight"
    (HERE / "fixture_border.json").write_text(json.dumps(fixture, indent=1) + "\n")

    total = sum(i["amount"] for i in intents)
    print(f"fixture written: {len(intents)} cross-border intents, total value "
          f"{total} dollar-equivalent, between a two-bank dollar zone and a "
          f"two-bank yen zone - and no rail yet connects them")
