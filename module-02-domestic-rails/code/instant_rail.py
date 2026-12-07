"""Lesson 9: instant rails - settled in seconds, always on."""

import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank, LedgerError, ASSET, LIABILITY

BANKS = ("Alder", "Birch", "Cedar", "Damson", "Elm", "Fir")
CUSTOMERS = {"Alder": "alice", "Birch": "bob", "Cedar": "carol",
             "Damson": "dana", "Elm": "ed", "Fir": "fay"}
PREFUND = 500          # what each bank parks in the pool before the day begins
CUTOFFS = (600, 1020)  # the batch rail's two daily cutoffs, minutes past midnight
NEXT_DAY = 1440 + CUTOFFS[0]  # miss the last cutoff and you wait for tomorrow's first


def make_fixture(count: int = 300) -> list[dict]:
    """Regenerate the module's seeded payment set: one day, six banks."""
    rng = random.Random(7)
    payments = []
    for _ in range(count):
        payer_bank, payee_bank = rng.sample(BANKS, 2)
        payments.append({"minute": rng.randrange(1440),
                         "amount": rng.randrange(10, 60),
                         "payer_bank": payer_bank, "payee_bank": payee_bank})
    payments.sort(key=lambda p: p["minute"])
    payments[-1]["minute"] = 1439  # the closing payment lands one minute before midnight
    return payments


def batch_arrival(minute: int) -> int:
    """When the deferred-net rail would deliver a payment submitted at `minute`."""
    for cutoff in CUTOFFS:
        if minute <= cutoff:
            return cutoff
    return NEXT_DAY


class InstantRail:
    """Wraps a World with a prefunded joint pool at the central bank.

    Each bank pre-posts PREFUND of its reserves into a pool line before the
    day begins. A payment then settles the moment it is submitted, any minute
    of any day, by sliding pool balances - the liquidity was positioned
    before the payment ever existed, which is the rail's whole trick.
    """

    def __init__(self, world: World):
        self.world = world
        for name in world.banks:
            world.central_bank.open(self.pool_line(name), LIABILITY)
            world.banks[name].open("instant pool", ASSET)
        for name in world.banks:
            self.prefund(name, PREFUND)

    def pool_line(self, bank_name: str) -> str:
        return f"{bank_name} pool"

    def pool_balance(self, bank_name: str) -> int:
        return self.world.central_bank.balance(self.pool_line(bank_name))

    def prefund(self, bank_name: str, amount: int) -> None:
        """Move reserves into the pool, on both tiers, before any payment."""
        cb = self.world.central_bank
        self.world.banks[bank_name].post(
            [("reserves", -amount), ("instant pool", amount)],
            memo="prefund the instant pool")
        cb.post([(cb.line(bank_name), -amount), (self.pool_line(bank_name), amount)],
                memo=f"{bank_name} prefunds the instant pool")
        self.assert_pools()

    def assert_pools(self) -> None:
        """The world invariants, extended: each bank's pool claim mirrors its line."""
        self.world.assert_world()
        for name, bank in self.world.banks.items():
            if bank.balance("instant pool") != self.pool_balance(name):
                raise LedgerError(f"pool mismatch: {name}'s books disagree with "
                                  f"the central bank's pool line")

    def settle_instant(self, amount: int, payer_bank: str, payer: str,
                       payee_bank: str, payee: str, minute: int) -> int:
        """Submit and settle in the same breath; returns the arrival minute."""
        payer_ledger = self.world.banks[payer_bank]
        payee_ledger = self.world.banks[payee_bank]
        if payer_ledger.balance(payer) < amount:
            raise LedgerError(f"REFUSED: {payer} cannot cover {amount}")
        if self.pool_balance(payer_bank) < amount:
            raise LedgerError(
                f"REFUSED: {payer_bank}'s pool holds {self.pool_balance(payer_bank)}, "
                f"cannot cover {amount} - the prefund is this rail's hard ceiling")
        # TODO(you): the pool-settle posting. Three ledgers move in the same
        # breath, and reserves proper never wake up - only pool balances slide:
        # - the payer's bank: the payer's deposit falls, its "instant pool"
        #   claim falls by the same amount;
        # - the payee's bank: its "instant pool" claim rises, the payee's
        #   deposit rises;
        # - the central bank: value slides from the payer bank's pool line to
        #   the payee bank's pool line.
        # Finish with self.assert_pools() so both tiers must still agree,
        # then return the arrival minute (which is `minute` itself: no cutoff).
        raise NotImplementedError


def main() -> None:
    world = World()
    for name in BANKS:
        world.admit(Bank(name))
        world.banks[name].open_deposit(CUSTOMERS[name])
        world.endow(name, CUSTOMERS[name], 2000)
    rail = InstantRail(world)
    assert sum(rail.pool_balance(name) for name in BANKS) == 6 * PREFUND, \
        "prefunding happens before the first payment: the pool is liquidity parked in advance"

    late = make_fixture()[-20:]
    batch_delays = []
    pool_floor = dict.fromkeys(BANKS, PREFUND)
    value_moved = 0
    for p in late:
        arrived = rail.settle_instant(
            p["amount"], p["payer_bank"], CUSTOMERS[p["payer_bank"]],
            p["payee_bank"], CUSTOMERS[p["payee_bank"]], p["minute"])
        assert arrived == p["minute"], \
            "instant means the arrival minute IS the submission minute - there is no cutoff to wait for"
        value_moved += p["amount"]
        batch_delays.append(batch_arrival(p["minute"]) - p["minute"])
        for name in BANKS:
            pool_floor[name] = min(pool_floor[name], rail.pool_balance(name))

    assert sum(rail.pool_balance(name) for name in BANKS) == 6 * PREFUND, \
        "the pool is a closed loop: payments slide the prefund between banks, never create or destroy it"
    assert min(batch_delays) > 0, \
        "every one of the day's last 20 misses the final cutoff: the batch rail makes them sleep over"
    assert late[-1]["minute"] == 1439, "the fixture closes one minute before midnight"

    for p, delay in list(zip(late, batch_delays))[:3]:
        print(f"minute {p['minute']:4d}  {p['payer_bank']:>6s} -> {p['payee_bank']:<6s} "
              f"{p['amount']:3d}   instant arrival {p['minute']}, batch arrival {p['minute'] + delay}")
    print("... (17 more)")
    print(f"minute 1439: instant arrival 1439; batch arrival {batch_arrival(1439)} - tomorrow's first cutoff")
    mean_batch = sum(batch_delays) / len(batch_delays)
    print(f"mean delay over the last 20: instant 0.0 min, batch {mean_batch:.1f} min")
    lowest = min(pool_floor, key=pool_floor.get)
    print(f"the price: {6 * PREFUND} parked in advance to move {value_moved}; "
          f"{lowest}'s pool fell lowest, to {pool_floor[lowest]} of {PREFUND}")
    print("settled in seconds at any hour: the liquidity was positioned before the payment ever arrived")


if __name__ == "__main__":
    main()
