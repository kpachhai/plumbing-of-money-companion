"""Lesson 2: the message is not the money - the instruction crosses, the value waits.

A SWIFT-style instruction is structured text about money, not money. This
file relays one instruction from the dollar zone to the yen zone as a
timestamped hop log, proves that its arrival changes no yen balance, and
only then settles the local yen leg out of the balance the dollar bank
already keeps at the yen bank. Amounts are dollar-equivalent units; the
currency toll is priced later in the module.
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Bank, World

ROUTE = ("Alder", "message network", "Kiri")
SEND_MINUTE = 540      # ann asks at 9am, dollar-zone time
MINUTES_PER_HOP = 2    # the message rail is fast; it was never the bottleneck
AMOUNT = 1_800         # dollar-equivalent
PREFUND = 50_000       # the balance Alder already keeps at Kiri


def build_zones() -> tuple[World, World]:
    """Two closed zones, plus the one arrangement that will later link them."""
    usd = World()
    alder = usd.admit(Bank("Alder"))
    alder.open_deposit("ann")
    usd.endow("Alder", "ann", 10_000)

    jpy = World()
    kiri = jpy.admit(Bank("Kiri"))
    kiri.open_deposit("hana")
    jpy.endow("Kiri", "hana", 2_000)
    # Alder keeps money at Kiri the way any customer would: a deposit on
    # Kiri's books, pre-funded some time ago. Lesson 3 names this account;
    # lesson 5 prices the idle pile.
    kiri.open_deposit("alder")
    jpy.endow("Kiri", "alder", PREFUND)
    return usd, jpy


def instruction() -> dict:
    """A SWIFT-style payment instruction: words about money, not money."""
    return {"reference": "PAY-001", "amount": AMOUNT,
            "payer": "ann", "payer_bank": "Alder",
            "payee": "hana", "payee_bank": "Kiri"}


def relay(message: dict, route: tuple, send_minute: int,
          minutes_per_hop: int) -> list[dict]:
    """Carry the message along the route, one timestamped hop at a time.

    Returns the hop log: one dict per hop, in travel order, each with
    "hop" (1, 2, ...), "from", "to", "minute" (the arrival time at "to",
    advancing by minutes_per_hop each hop) and "message" (the same dict,
    unchanged - a hop copies words, it never edits a ledger).
    """
    hops = []
    minute = send_minute
    for number, (sender, receiver) in enumerate(zip(route, route[1:]), start=1):
        minute += minutes_per_hop
        hops.append({"hop": number, "from": sender, "to": receiver,
                     "minute": minute, "message": message})
    return hops


def snapshot(world: World) -> dict:
    """Every balance in the zone, frozen: the trial balance of a whole World."""
    frozen = {"central bank": {name: account.balance for name, account
                               in world.central_bank.accounts.items()}}
    for bank_name, bank in world.banks.items():
        frozen[bank_name] = {name: account.balance
                             for name, account in bank.accounts.items()}
    return frozen


def diff(before: dict, after: dict) -> list[tuple]:
    """(ledger, account, delta) for every balance that moved."""
    changes = []
    for ledger_name, accounts in after.items():
        for account_name, balance in accounts.items():
            delta = balance - before[ledger_name][account_name]
            if delta:
                changes.append((ledger_name, account_name, delta))
    return changes


if __name__ == "__main__":
    usd, jpy = build_zones()
    dollars_at_start = snapshot(usd)
    yen_before_message = snapshot(jpy)

    message = instruction()
    hops = relay(message, ROUTE, SEND_MINUTE, MINUTES_PER_HOP)
    for hop in hops:
        print(f"minute {hop['minute']:>4}  hop {hop['hop']}: "
              f"{hop['from']} -> {hop['to']}  carrying {message['reference']} "
              f"({message['amount']} for {message['payee']})")
    assert hops[-1]["to"] == "Kiri", "the instruction must reach the yen bank"
    assert relay(message, ROUTE, SEND_MINUTE, MINUTES_PER_HOP) == hops, \
        "the relay is deterministic: same route, same clock, same log"
    assert snapshot(jpy) == yen_before_message, \
        "the message has arrived at Kiri and not one yen balance has changed"
    print("the instruction is at Kiri; every yen ledger reads exactly as before")

    # Now, and only now, money moves - locally, inside the yen zone, out of
    # the balance Alder already keeps at Kiri.
    jpy.submit(message["amount"], "Kiri", "alder", "Kiri", message["payee"])
    assert jpy.settle() == 1, "the local yen leg settles on Kiri's books alone"
    changes = sorted(diff(yen_before_message, snapshot(jpy)))
    for ledger_name, account_name, delta in changes:
        print(f"  moved on {ledger_name}'s books: {account_name} {delta:+}")
    assert changes == [("Kiri", "alder", -AMOUNT), ("Kiri", "hana", AMOUNT)], \
        "one ledger changed, Kiri's: Alder's balance down, hana's up - " \
        "no reserves, no central bank, no border"
    jpy.assert_world()
    assert snapshot(usd) == dollars_at_start, \
        "the dollar zone never moved in this lesson; lesson 3 walks ann's leg"

    print(f"the message crossed the border in {len(hops)} hops and moved "
          f"nothing; the money never crossed at all - a local posting at Kiri "
          f"paid hana from the balance Alder already held there")
