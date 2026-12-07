"""Project: the margin engine - the module, assembled and run once."""
import random
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from miniledger import World, Bank
from binomial_pricer import binomial_call
from greeks import greeks
from funding_loop import funding_step
from ccp import novate, walk_waterfall, TRADES

INITIAL_MARGIN, MAINTENANCE, CONTRACTS = 1_000.0, 700.0, 60

def build_world() -> World:
    world = World()
    broker = world.admit(Bank("Clearing Member"))
    broker.open_deposit("fund")
    broker.open("margin held", "liability")
    world.endow("Clearing Member", "fund", 20_000)
    return world

def run_engine() -> dict:
    """Margin cycle, funding loop, Greeks dashboard and CCP default, once."""
    world = build_world()
    broker = world.banks["Clearing Member"]

    # 1. the margin cycle, with every flow posted to the ledger
    rng = random.Random(31)
    prices = [100.0]
    for _ in range(30):
        prices.append(prices[-1] * (1 + rng.uniform(-0.025, 0.022)))
    balance, calls = INITIAL_MARGIN, 0
    broker.post([("fund", -int(INITIAL_MARGIN)), ("margin held", int(INITIAL_MARGIN))],
                memo="initial margin")
    for yesterday, today in zip(prices, prices[1:]):
        balance += (today - yesterday) * CONTRACTS
        if balance < MAINTENANCE:
            top_up = int(INITIAL_MARGIN - balance)
            broker.post([("fund", -top_up), ("margin held", top_up)], memo="margin call")
            balance = INITIAL_MARGIN
            calls += 1
    world.assert_world()

    # 2. the funding loop
    mark, index = 108.0, 100.0
    gap_start = abs(mark - index)
    for _ in range(60):
        mark, _fee = funding_step(mark, index)
    gap_end = abs(mark - index)

    # 3. the Greeks dashboard, from this module's own pricer
    g = greeks(100.0, 100.0, 0.30, 1.0)

    # 4. novation and one default, through the agreed waterfall
    nets = novate(TRADES)
    used = walk_waterfall(550)

    return {
        "calls": calls,
        "margin_balance": balance,
        "gap_start": gap_start,
        "gap_end": gap_end,
        "funding_gap_closed": gap_end < gap_start / 4,
        "delta": g["delta"],
        "gamma": g["gamma"],
        "nets": nets,
        "waterfall": used,
        "balanced": broker.totals()["asset"] ==
                    broker.totals()["liability"] + broker.totals()["equity"],
    }

if __name__ == "__main__":
    report = run_engine()
    assert report["calls"] >= 1, "the seeded path must call at least once"
    assert report["margin_balance"] >= MAINTENANCE
    assert report["funding_gap_closed"], "the funding loop must pull mark to index"
    assert 0.4 < report["delta"] < 0.7 and report["gamma"] > 0
    assert sum(report["nets"].values()) == 0
    assert report["waterfall"][0][0] == "variation margin"
    assert report["balanced"], "every flow posted, and the sheet still balances"
    print(f"margin: {report['calls']} call(s), balance {report['margin_balance']:,.2f}")
    print(f"funding: gap {report['gap_start']:.2f} -> {report['gap_end']:.4f}")
    print(f"greeks at the money: delta {report['delta']:.3f}, gamma {report['gamma']:.4f}")
    print(f"CCP: nets {report['nets']}, waterfall used "
          f"{len(report['waterfall'])} layer(s)")
    print("margined, funded, measured and cleared: the safety net holds the amplifier")
