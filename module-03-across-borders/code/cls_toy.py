"""Lesson 12: a CLS-style hub - net per currency, settle both legs as one.

Six member banks, thirty seeded FX trades, two currencies. The hub nets
each member's obligations per currency, then settles only the nets through
one atomic PvP step. The numbers are the toy's own; what it reproduces is
the SHAPE of the real system's saving - members fund a fraction of the
gross value they settle. The real coverage and netting figures live in the
lesson prose under an <AsOf> date.
"""

import random
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import Bank, LedgerError, World

BANKS = ("Alder", "Birch", "Cedar", "Dogwood", "Elm", "Fir")
TRADE_COUNT = 30
RATE = 150   # yen per dollar, one stylised mid held fixed all day


def fixture() -> list[tuple[str, str, int, int]]:
    """Thirty seeded FX trades: (seller, buyer, usd_amount, jpy_amount).

    The seller delivers dollars and receives yen; the buyer the reverse.
    """
    rng = random.Random(11)
    trades = []
    for _ in range(TRADE_COUNT):
        seller, buyer = rng.sample(BANKS, 2)
        usd_amount = rng.randint(10, 500)
        trades.append((seller, buyer, usd_amount, usd_amount * RATE))
    return trades


def net_per_currency(trades: list) -> tuple[dict[str, int], dict[str, int]]:
    """The per-currency netting: dollars against dollars, yen against yen."""
    # TODO(you): the per-currency netting.
    # CLS nets dollars against dollars and yen against yen - NEVER across
    # currencies; there is no exchange rate inside a netting engine.
    # Start two dicts at {name: 0 for name in BANKS}. Per trade
    # (seller, buyer, usd_amount, jpy_amount):
    #   usd_net[seller] -= usd_amount    the seller delivers dollars
    #   usd_net[buyer]  += usd_amount    the buyer receives them
    #   jpy_net[buyer]  -= jpy_amount    the buyer delivers yen
    #   jpy_net[seller] += jpy_amount    the seller receives them
    # Assert each dict sums to zero (one member's receipt is another
    # member's delivery), then return (usd_net, jpy_net).
    raise NotImplementedError


def build_hub(usd_net: dict, jpy_net: dict) -> tuple[World, World]:
    """One hub bank per currency; members pre-fund only their pay-ins."""
    usd, jpy = World(), World()
    hub_usd = usd.admit(Bank("CLS"))
    hub_jpy = jpy.admit(Bank("CLS"))
    for name in BANKS:
        hub_usd.open_deposit(name)
        hub_jpy.open_deposit(name)
        if usd_net[name] < 0:
            usd.endow("CLS", name, -usd_net[name])
        if jpy_net[name] < 0:
            jpy.endow("CLS", name, -jpy_net[name])
    return usd, jpy


def pvp_settle(usd: World, jpy: World, usd_net: dict, jpy_net: dict) -> None:
    """Lesson 11's primitive at hub scale: every member's nets in both
    currencies settle as one atomic step, or nothing settles at all."""
    # -- validation prelude: every check before anything moves
    for name in BANKS:
        if usd.banks["CLS"].balance(name) + usd_net[name] < 0:
            raise LedgerError(f"REFUSED whole: {name} has not funded its dollar pay-in")
        if jpy.banks["CLS"].balance(name) + jpy_net[name] < 0:
            raise LedgerError(f"REFUSED whole: {name} has not funded its yen pay-in")
    usd.banks["CLS"].post(
        [(name, usd_net[name]) for name in BANKS if usd_net[name] != 0],
        memo="CLS dollar nets")
    jpy.banks["CLS"].post(
        [(name, jpy_net[name]) for name in BANKS if jpy_net[name] != 0],
        memo="CLS yen nets")
    usd.assert_world()
    jpy.assert_world()


if __name__ == "__main__":
    trades = fixture()
    assert fixture() == trades, \
        "seeded randomness: the same trading day on every run, on every machine"
    usd_net, jpy_net = net_per_currency(trades)
    for name in BANKS:
        assert jpy_net[name] == -RATE * usd_net[name], (
            "the toy's single fixed rate makes the yen book a mirror of the "
            "dollar book; real CLS nets many currencies with no such mirror")

    gross_usd = sum(t[2] for t in trades)
    gross_jpy = sum(t[3] for t in trades)
    payin_usd = sum(-n for n in usd_net.values() if n < 0)
    payin_jpy = sum(-n for n in jpy_net.values() if n < 0)

    usd_world, jpy_world = build_hub(usd_net, jpy_net)
    for name in BANKS:
        assert usd_world.banks["CLS"].balance(name) == max(0, -usd_net[name]), \
            "queued is not settled: before the window, only pay-ins sit at the hub"
    pvp_settle(usd_world, jpy_world, usd_net, jpy_net)
    for name in BANKS:
        assert usd_world.banks["CLS"].balance(name) == max(0, usd_net[name]), \
            "dollar pay-ins drain to zero and pay-outs arrive in full - the hub keeps nothing"
        assert jpy_world.banks["CLS"].balance(name) == max(0, jpy_net[name]), \
            "yen pay-ins drain to zero and pay-outs arrive in full - the hub keeps nothing"

    gross_equiv = gross_usd + gross_jpy // RATE      # in dollar equivalents
    funding_equiv = payin_usd + payin_jpy // RATE
    assert funding_equiv < gross_equiv, \
        "netting must shrink the funding: offsetting obligations cancel at the hub"
    reduction = 100.0 * (1 - funding_equiv / gross_equiv)

    print(f"trades settled            {len(trades)}")
    print(f"gross obligations         {gross_usd} dollars + {gross_jpy} yen")
    print(f"pay-ins after netting     {payin_usd} dollars + {payin_jpy} yen")
    print(f"funding vs gross          {funding_equiv} vs {gross_equiv} (dollar equivalent)")
    print(f"funding reduction         {reduction:.1f}%")
    print("a CLS-shaped hub nets per currency and settles only the nets, "
          "both legs at one instant - members fund a fraction of the gross "
          "they settle, which is the shape of the real system's saving")
