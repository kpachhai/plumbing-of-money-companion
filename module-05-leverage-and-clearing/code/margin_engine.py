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
    # TODO(you): drive the module once and fill in the report.
    # 1. MARGIN. Post the initial margin, then run the 30-day seeded price
    #    path from lesson 12: apply each day's move to the balance, and when
    #    it drops below MAINTENANCE post a top-up back to INITIAL_MARGIN and
    #    count a call. Record "calls" and "margin_balance".
    # 2. FUNDING. Run 60 intervals of funding_step from mark 108, index 100.
    #    Record "gap_start", "gap_end" and "funding_gap_closed".
    # 3. GREEKS. Call greeks(100, 100, 0.30, 1.0); record "delta" and "gamma".
    # 4. CLEARING. novate(TRADES) for "nets", walk_waterfall(550) for
    #    "waterfall", and record "balanced" from the broker's own totals.
    raise NotImplementedError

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
