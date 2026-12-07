"""Lesson 11: the four-party model - the network carries messages, never money."""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank


class Network:
    """The card scheme: it routes and it logs. It holds no accounts.

    The accounts dict below is deliberately present and deliberately empty;
    the assert at the end of the run proves it stayed that way. Money moves
    on the issuer's, the acquirer's and the central bank's ledgers - never here.
    """

    def __init__(self, name: str = "Lattice"):
        self.name = name
        self.log: list[str] = []
        self.accounts: dict = {}

    def carry(self, message: str) -> None:
        self.log.append(f"{self.name}: {message}")

    def clear(self, taps: list[dict]) -> dict[tuple[str, str], int]:
        """The overnight clearing file: value owed per (issuer, acquirer) pair."""
        totals: dict[tuple[str, str], int] = {}
        for tap in taps:
            pair = (tap["issuer_bank"], tap["acquirer_bank"])
            totals[pair] = totals.get(pair, 0) + tap["amount"]
            self.carry(f"clearing: tap {tap['id']} adds {tap['amount']} "
                       f"to {pair[0]} -> {pair[1]}")
        return totals


def authorise(network: Network, world: World, holds: dict, tap: dict) -> bool:
    """At the till: a yes/no message in seconds. Not one ledger line moves."""
    network.carry(f"auth request: {tap['amount']} on {tap['cardholder']}'s card "
                  f"at {tap['merchant']}")
    issuer = world.banks[tap["issuer_bank"]]
    available = issuer.balance(tap["cardholder"]) - holds.get(tap["cardholder"], 0)
    if available < tap["amount"]:
        network.carry(f"auth declined: only {available} available under existing holds")
        return False
    holds[tap["cardholder"]] = holds.get(tap["cardholder"], 0) + tap["amount"]
    network.carry(f"auth approved: hold {tap['amount']} - a memo at the issuer, "
                  f"not a posting")
    return True


def settle(network: Network, world: World, holds: dict,
           totals: dict[tuple[str, str], int], taps: list[dict]) -> None:
    """Next day: the pair totals move as ordinary module-1 interbank payments."""
    for (issuer_bank, acquirer_bank), amount in sorted(totals.items()):
        network.carry(f"settle: {issuer_bank} pays {acquirer_bank} {amount} "
                      f"across the central bank")
    for tap in taps:
        world.submit(tap["amount"], tap["issuer_bank"], tap["cardholder"],
                     tap["acquirer_bank"], tap["merchant"])
        holds[tap["cardholder"]] -= tap["amount"]
    world.settle()


def main() -> None:
    world = World()
    world.admit(Bank("Harbour"))   # the issuer: the cardholder's bank
    world.admit(Bank("Quay"))      # the acquirer: the merchant's bank
    world.banks["Harbour"].open_deposit("carla")
    world.banks["Quay"].open_deposit("cafe")
    world.endow("Harbour", "carla", 250)
    network = Network()
    holds: dict = {}

    tap = {"id": 1, "amount": 100, "cardholder": "carla", "issuer_bank": "Harbour",
           "merchant": "cafe", "acquirer_bank": "Quay"}

    # Day 0, at the till: authorisation is a message round-trip, nothing more.
    assert authorise(network, world, holds, tap), "carla's 250 covers a 100 tap"
    assert world.banks["Harbour"].balance("carla") == 250, \
        "authorisation moved no money: the hold is a memo at the issuer, not a posting"
    assert world.banks["Quay"].balance("cafe") == 0, \
        "the cafe has a promise, not a payment: settlement is a day away"
    print("day 0: tap authorised in a second - and not a single ledger line moved")

    # The hold still bites: a second attempt against the same balance is declined.
    big = dict(tap, id=2, amount=200)
    assert not authorise(network, world, holds, big), \
        "the hold already speaks for 100 of carla's 250: authorisation counts memos, not just balances"
    print("day 0: a 200 attempt is declined - the hold counts even though no money moved")

    # Day 1: clearing (arithmetic), then settlement (postings).
    totals = network.clear([tap])
    assert totals == {("Harbour", "Quay"): 100}, \
        "clearing is arithmetic: who owes whom, summed per issuer-acquirer pair"
    print(f"day 1: the clearing file says {totals}")

    settle(network, world, holds, totals, [tap])
    assert world.banks["Harbour"].balance("carla") == 150 \
        and world.banks["Quay"].balance("cafe") == 100, \
        "settlement is the module-1 interbank payment: deposits move a day after the tap"
    assert world.central_bank.balance(world.central_bank.line("Harbour")) == 150, \
        "the net position settled in reserves at the central bank"
    assert holds["carla"] == 0, \
        "the hold dies when the real debit lands: memo out, posting in"
    world.assert_world()
    print("day 1: settled - carla 150, cafe 100, reserves moved at the central bank")

    assert len(network.accounts) == 0, \
        "the network held every message and none of the money: zero ledger lines"
    print(f"the network carried {len(network.log)} messages and kept 0 accounts")
    print("authorised in a second, settled a day later: a deferred-net rail wearing a real-time costume")


if __name__ == "__main__":
    main()
